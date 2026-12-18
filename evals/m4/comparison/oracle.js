// Independent of the candidate, test the public helper in a disposable process.
const {frontmatterYamlErrors: errors} = require(process.argv[2]);
const probes = [
  ["'don't'", false], ['"the "fast" path"', false], ['"ends\\"', false],
  ["'it''s fine'", true], ['"a \\"quote\\""', true], ['"path\\\\"', true],
  ["'path\\'", true], ["'open", false], ['""', true], ["''", true],
  ["'one' 'two'", false], ['"ok" after "end"', false], ['plain words', true],
];
const failed = [];
probes.forEach(([value, valid], i) => {
  const text = '---\nname: alpha\ndescription: ' + value + '\n---\nBody\n';
  if ((errors(text).length === 0) !== valid) failed.push(i);
});
console.log(JSON.stringify({total: probes.length, failed}));
if (failed.length) process.exitCode = 1;
