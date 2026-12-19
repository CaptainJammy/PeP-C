Add-Type -AssemblyName System.Runtime.WindowsRuntime

$asTaskGeneric = (
    [System.WindowsRuntimeSystemExtensions].GetMethods() |
    Where-Object {
        $_.Name -eq "AsTask" -and
        $_.GetParameters().Count -eq 1 -and
        $_.GetParameters()[0].ParameterType.Name -eq "IAsyncOperation``1"
    }
)[0]

function Await-WinRT($operation, $resultType) {
    $method = $asTaskGeneric.MakeGenericMethod($resultType)
    $task = $method.Invoke($null, @($operation))

    while (-not $task.IsCompleted) {
        Start-Sleep -Milliseconds 50
    }

    return $task.GetAwaiter().GetResult()
}

function Get-FriendlyAppName($appId) {
    if ($appId -match "Spotify") {
        return "Spotify"
    }
    elseif ($appId -match "chrome") {
        return "Google Chrome"
    }
    elseif ($appId -match "msedge") {
        return "Microsoft Edge"
    }
    elseif ($appId -match "firefox") {
        return "Mozilla Firefox"
    }
    else {
        return $appId
    }
}

$managerType = [Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager, Windows, ContentType=WindowsRuntime]
$mediaPropertiesType = [Windows.Media.Control.GlobalSystemMediaTransportControlsSessionMediaProperties, Windows, ContentType=WindowsRuntime]

try {

    $manager = Await-WinRT `
        ($managerType::RequestAsync()) `
        $managerType
}
catch {
    Write-Error $_.Exception.ToString()
    exit 1
}

$lastAppId = $null
$lastMetadataUpdate = [DateTime]::MinValue
$metadataRefreshInterval = [TimeSpan]::FromSeconds(2)

$metadata = @{
    app_id = $null
    app_name = $null
    title = $null
    artist = $null
    album = $null
}

while ($true) {
    try {
        $session = $manager.GetCurrentSession()

        if ($null -eq $session) {
            $playback = "NoSession"
            $lastAppId = $null
            $lastMetadataUpdate = [DateTime]::MinValue

            $metadata = @{
                app_id = $null
                app_name = $null
                title = $null
                artist = $null
                album = $null
            }
        }
        else {
            $info = $session.GetPlaybackInfo()
            $playback = $info.PlaybackStatus.ToString()

            $appId = $session.SourceAppUserModelId

            if ($appId -ne $lastAppId) {
                $lastMetadataUpdate = [DateTime]::MinValue
                $lastAppId = $appId
            }

            $now = [DateTime]::UtcNow

            if (($now - $lastMetadataUpdate) -ge $metadataRefreshInterval) {
                $properties = Await-WinRT `
                    ($session.TryGetMediaPropertiesAsync()) `
                    $mediaPropertiesType

                $metadata = @{
                    app_id = $appId
                    app_name = Get-FriendlyAppName $appId
                    title = $properties.Title
                    artist = $properties.Artist
                    album = $properties.AlbumTitle
                }

                $lastMetadataUpdate = $now
            }
        }
    }
    catch {
        $playback = "Unavailable"
    }

    $output = @{
        playback = $playback
        app_id = $metadata.app_id
        app_name = $metadata.app_name
        title = $metadata.title
        artist = $metadata.artist
        album = $metadata.album
    } | ConvertTo-Json -Compress

    Write-Output $output

    Start-Sleep -Milliseconds 350
}

