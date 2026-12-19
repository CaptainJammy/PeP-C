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

$managerType = [Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager, Windows, ContentType=WindowsRuntime]

try {
    Write-Output "Requesting session manager..."

    $manager = Await-WinRT `
        ($managerType::RequestAsync()) `
        $managerType

    Write-Output "Session manager acquired."
}
catch {
    Write-Error $_.Exception.ToString()
    exit 1
}

while ($true) {
    try {
        $session = $manager.GetCurrentSession()

        if ($null -eq $session) {
            Write-Output "NoSession"
        }
        else {
            $info = $session.GetPlaybackInfo()
            Write-Output $info.PlaybackStatus.ToString()
        }
    }
    catch {
        Write-Output "Unavailable"
    }

    Start-Sleep -Milliseconds 350
}

