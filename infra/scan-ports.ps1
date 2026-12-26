<#
.SYNOPSIS
Tries every TCP port of the server from this PC and names the open ones.

.DESCRIPTION
The proof of SEC-4: from outside, only port 443 answers. It does not try UDP.
A port that does not answer looks the same when the network is gone, so after
each group of ports, port 443 is tried again. If it stops answering, the scan
stops with FAIL. Trying all ports takes about 10 to 15 minutes. Keep the PC awake.
Run it on your own PC, in the repository's folder:

    powershell -ExecutionPolicy Bypass -File infra\scan-ports.ps1

It asks for the address. Never write the address into this file, because the
repository is public. The script never prints it, but what you type stays on the
screen, so copy only the last two lines into a chat.

.PARAMETER Address
The server's public IPv4 address, which is the Elastic IP.

.PARAMETER From
The first port to try.

.PARAMETER To
The last port to try.

.OUTPUTS
Two lines: the open ports, and PASS or FAIL. Exit status 0 when port 443 is the
only open one and kept answering, 1 otherwise.

.NOTES
Throws when the address is not an IP address.
#>
param(
    [Parameter(Mandatory = $true)] [string] $Address,
    [int] $From = 1,
    [int] $To = 65535
)

$ErrorActionPreference = 'Stop'

# How many ports are tried at once, and how long each one has to answer. A
# firewall that drops the request never answers, so every group waits this long.
$batchSize = 500
$timeoutMs = 2000

# Tries one port once.
# Parameters: the port. Reads $ip and $timeoutMs.
# Returns: $true when it answers in time, $false otherwise. Throws: never.
function Test-Port([int] $Port) {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        return $client.ConnectAsync($ip, $Port).Wait($timeoutMs)
    } catch {
        return $false
    } finally {
        $client.Close()
    }
}

$ip = [System.Net.IPAddress]::Parse($Address.Trim())
$open = @()
$lost = $false

for ($start = $From; $start -le $To; $start += $batchSize) {
    $end = [Math]::Min($start + $batchSize - 1, $To)
    Write-Progress -Activity 'Scanning' -Status "ports $start to $end" `
        -PercentComplete (100 * ($start - $From) / ($To - $From + 1))

    $attempts = @(foreach ($port in $start..$end) {
        $client = New-Object System.Net.Sockets.TcpClient
        [pscustomobject]@{ Port = $port; Client = $client; Task = $client.ConnectAsync($ip, $port) }
    })

    # A refused connection is reported as an error here. It only means "closed".
    try {
        $null = [System.Threading.Tasks.Task]::WaitAll(
            [System.Threading.Tasks.Task[]] $attempts.Task, $timeoutMs)
    } catch { }

    foreach ($attempt in $attempts) {
        if ($attempt.Task.Status -eq 'RanToCompletion') { $open += $attempt.Port }
        $attempt.Client.Close()
    }

    if ($open -contains 443 -and -not (Test-Port 443)) {
        $lost = $true
        break
    }
}
Write-Progress -Activity 'Scanning' -Completed

$list = if ($open) { $open -join ', ' } else { 'none' }
$last = if ($lost) { $end } else { $To }
Write-Output "Scanned ports $From to $last. Open: $list"

if ($lost) {
    Write-Output 'FAIL: port 443 stopped answering, so the connection was lost and the scan proves nothing.'
    exit 1
}
if ($open.Count -eq 1 -and $open[0] -eq 443) {
    Write-Output 'PASS: only port 443 is open.'
    exit 0
}
Write-Output 'FAIL: expected port 443 and no other.'
exit 1
