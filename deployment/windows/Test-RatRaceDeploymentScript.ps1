param([Parameter(Mandatory)][string[]]$Path)

# Inspect the final scripts without executing any deployment operations.
$protectedNames = @(Get-Variable -Scope Global | Where-Object {
    $_.Options -band [System.Management.Automation.ScopedItemOptions]::AllScope -and
    ($_.Options -band [System.Management.Automation.ScopedItemOptions]::ReadOnly -or
     $_.Options -band [System.Management.Automation.ScopedItemOptions]::Constant)
} | Select-Object -ExpandProperty Name)

foreach ($file in $Path) {
    $resolved = (Resolve-Path -LiteralPath $file -ErrorAction Stop).ProviderPath
    $tokens = $errorsFound = $null
    $tree = [System.Management.Automation.Language.Parser]::ParseFile($resolved, [ref]$tokens, [ref]$errorsFound)
    if ($errorsFound.Count) { throw "$resolved $errorsFound" }
    $writes = $tree.FindAll({
        param($node)
        $node -is [System.Management.Automation.Language.AssignmentStatementAst] -or
        $node -is [System.Management.Automation.Language.ForEachStatementAst] -or
        $node -is [System.Management.Automation.Language.ParameterAst]
    }, $true)
    foreach ($write in $writes) {
        $target = if ($write -is [System.Management.Automation.Language.ParameterAst]) {
            $write.Name
        } elseif ($write -is [System.Management.Automation.Language.ForEachStatementAst]) {
            $write.Variable
        } else { $write.Left }
        while ($target -is [System.Management.Automation.Language.AttributedExpressionAst]) {
            $target = $target.Child
        }
        if ($target -is [System.Management.Automation.Language.VariableExpressionAst] -and
            ($target.VariablePath.UserPath -replace '^(global|local|script|private):','') -in $protectedNames) {
            throw "$resolved line $($target.Extent.StartLineNumber) writes to protected variable $target"
        }
    }
}
