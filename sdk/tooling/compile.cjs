// Trusted build-time compiler, not a plugin runner. Input is a single TS
// script via stdin. Never resolve a plugin's tsconfig, imports or references.
const fs = require("node:fs");
const path = require("node:path");
const ts = require("typescript");
const source = fs.readFileSync(0, "utf8");
const root = path.resolve(__dirname, "virtual-main.ts");
const types = path.resolve(__dirname, "../types/edgez.d.ts");
const libDir = path.resolve(__dirname, "node_modules/typescript/lib");
const parsed = ts.createSourceFile(root, source, ts.ScriptTarget.ES2020, true, ts.ScriptKind.TS);
if (ts.isExternalModule(parsed) || parsed.referencedFiles.length ||
    parsed.typeReferenceDirectives.length || parsed.libReferenceDirectives.length ||
    parsed.hasNoDefaultLib) {
  console.error("Expected a single script; imports, exports and reference directives are unsupported.");
  process.exit(1);
}
let unsupported = false;
function inspect(n) {
  if (ts.isImportDeclaration(n) || ts.isImportEqualsDeclaration(n) ||
      ts.isExportDeclaration(n) || ts.isExportAssignment(n) ||
      ts.isImportTypeNode(n) ||
      ts.isCallExpression(n) && n.expression.kind === ts.SyntaxKind.ImportKeyword) unsupported = true;
  ts.forEachChild(n, inspect);
}
inspect(parsed);
if (unsupported) { console.error("Module loading is unsupported."); process.exit(1); }
const options = { target: ts.ScriptTarget.ES2020, module: ts.ModuleKind.None,
  strict: true, noEmitOnError: true, types: [], lib: ["lib.es2020.d.ts"],
  noResolve: true, noUncheckedIndexedAccess: true, skipLibCheck: false,
  newLine: ts.NewLineKind.LineFeed, outFile: path.join(__dirname, "virtual-main.js") };
const host = ts.createCompilerHost(options);
const allowed = (file) => {
  const resolved = path.resolve(file);
  return resolved === types || path.dirname(resolved) === libDir && /^lib\.[a-z0-9.]+\.d\.ts$/.test(path.basename(resolved));
};
const originalRead = host.readFile.bind(host);
host.readFile = (file) => path.resolve(file) === root ? source : allowed(file) ? originalRead(file) : undefined;
host.fileExists = (file) => path.resolve(file) === root || (allowed(file) && fs.existsSync(file));
host.getSourceFile = (file, languageVersion) => {
  const data = host.readFile(file);
  return data === undefined ? undefined : ts.createSourceFile(file,data,languageVersion,true);
};
let output = "";
host.writeFile = (name,data) => {
  if (path.basename(name) !== "virtual-main.js") throw new Error("Unexpected output");
  output = data;
};
const program = ts.createProgram([root,types],options,host);
const result = program.emit();
const errors = ts.getPreEmitDiagnostics(program).concat(result.diagnostics);
if (errors.length || result.emitSkipped || !output.trim()) {
  console.error(ts.formatDiagnosticsWithColorAndContext(errors,{
    getCurrentDirectory:()=>__dirname,getCanonicalFileName:f=>path.basename(f),getNewLine:()=>"\n"
  }));
  process.exit(1);
}
process.stdout.write(output);
