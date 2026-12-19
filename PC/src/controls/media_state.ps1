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
    $task.Wait(-1) | Out-Null
    return $task.Result
}

$managerType = [Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager, Windows, ContentType=WindowsRuntime]

while ($true) {
    try {
        $manager = Await-WinRT `
            ($managerType::RequestAsync()) `
            $managerType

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

    Start-Sleep -Seconds 0.35
}

