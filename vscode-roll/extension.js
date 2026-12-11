// Roll for VS Code: colors come from syntaxes/roll.tmLanguage.json.  This file
// adds one live diagnostic: on open and save, it runs `repl.py FILE --check`
// and shows any Lexical or Parse error as a squiggle at its line and column.
const childProcess = require('child_process');
const fs = require('fs');
const path = require('path');

const ERROR_LINE = /^(Lexical|Parse) error at line (\d+), col (\d+): (.*)$/m;

/** Turn --check output into {stage, line, col, message} (1-based), or null if clean. */
function parseCheckOutput(text) {
  const match = ERROR_LINE.exec(text);
  if (!match) return null;
  return { stage: match[1], line: Number(match[2]), col: Number(match[3]), message: match[4] };
}

/** Find repl.py: the configured path, else the nearest folder at or above the file that has one. */
function findRepl(filePath, configured) {
  if (configured) return fs.existsSync(configured) ? configured : null;
  let dir = path.dirname(filePath);
  for (;;) {
    const candidate = path.join(dir, 'repl.py');
    if (fs.existsSync(candidate)) return candidate;
    const parent = path.dirname(dir);
    if (parent === dir) return null;
    dir = parent;
  }
}

function defaultPython() {
  return process.platform === 'win32' ? 'python' : 'python3';
}

function activate(context) {
  const vscode = require('vscode');
  const diagnostics = vscode.languages.createDiagnosticCollection('roll');
  context.subscriptions.push(diagnostics);

  function check(document) {
    if (document.languageId !== 'roll' || document.uri.scheme !== 'file') return;
    const config = vscode.workspace.getConfiguration('roll');
    const repl = findRepl(document.fileName, config.get('replPath'));
    if (!repl) return;                       // not inside a Roll project: colors only
    const python = config.get('pythonPath') || defaultPython();
    childProcess.execFile(python, [repl, document.fileName, '--check'], { timeout: 5000 },
      (_error, stdout) => {
        const found = parseCheckOutput(stdout || '');
        if (!found) {
          diagnostics.delete(document.uri);
          return;
        }
        const start = new vscode.Position(found.line - 1, found.col - 1);
        const word = document.getWordRangeAtPosition(start);
        const range = word || new vscode.Range(start, start.translate(0, 1));
        const diagnostic = new vscode.Diagnostic(range, found.message, vscode.DiagnosticSeverity.Error);
        diagnostic.source = `roll (${found.stage})`;
        diagnostics.set(document.uri, [diagnostic]);
      });
  }

  context.subscriptions.push(
    vscode.workspace.onDidOpenTextDocument(check),
    vscode.workspace.onDidSaveTextDocument(check),
    vscode.workspace.onDidCloseTextDocument((doc) => diagnostics.delete(doc.uri)),
  );
  vscode.workspace.textDocuments.forEach(check);
}

function deactivate() {}

module.exports = { activate, deactivate, parseCheckOutput, findRepl };
