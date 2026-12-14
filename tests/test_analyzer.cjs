const test=require("node:test"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const {analyzePassword}=require("../static/js/analyzer.js");
const blocklist=new Set(fs.readFileSync(path.join(__dirname,"../data/common_passwords.txt"),"utf8").trim().split(/\r?\n/));
test("classifications",()=>{for(const [value,expected] of [["123456","Weak"],["password","Weak"],["admin123","Weak"],["A!9x","Weak"],["aaaaaaaaaaaaaaaaaaaa","Weak"],["gV8!hZ2#sL7@wK6?","Strong"],["Hello@123","Weak"],["gV8!hZ2#sL","Medium"]])assert.equal(analyzePassword(value,blocklist).strength,expected)});
test("validation",()=>{assert.throws(()=>analyzePassword("",blocklist));assert.throws(()=>analyzePassword("a".repeat(129),blocklist))});
test("Unicode and patterns",()=>{assert.equal(analyzePassword("你好 🌍 café",blocklist).length,9);assert.ok(analyzePassword("abcabcabcabcabcabc",blocklist).patterns.includes("Repetition"));assert.ok(analyzePassword("PASSWORD",blocklist).common)});
