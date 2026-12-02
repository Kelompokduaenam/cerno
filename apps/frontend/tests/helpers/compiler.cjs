// Stable compiler API for fixtures; production tsc remains TypeScript 7.
const ts = require('typescript-compiler-api');
if (typeof ts.transpileModule !== 'function' || !ts.ModuleKind) throw new Error('Install frontend devDependencies before running fixtures.');
module.exports = ts;
