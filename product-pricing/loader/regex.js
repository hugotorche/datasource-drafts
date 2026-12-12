function compileRegex(pattern) {
  const source = String(pattern);
  const match = source.match(/^\/([\s\S]*)\/([gimsuy]*)$/);
  if (!match) {
    return new RegExp(source);
  }
  return new RegExp(match[1], match[2]);
}

module.exports = { compileRegex };
