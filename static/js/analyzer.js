function analyzePassword(password, blocklist) {
 const chars=Array.from(password);
 if(!chars.length||chars.length>128)throw Error("Enter 1–128 characters.");
 const lower=password.toLowerCase(),common=blocklist.has(lower);
 const types={uppercase:/\p{Lu}/u.test(password),lowercase:/\p{Ll}/u.test(password),numbers:/\p{Nd}/u.test(password),special:/[^\p{L}\p{N}\s]/u.test(password)};
 const patterns=[];
 if(/(.)\1{2,}/su.test(lower)||/(.{2,12})\1{2,}/su.test(lower))patterns.push("Repetition");
 if(["abcdefghijklmnopqrstuvwxyz","0123456789","qwertyuiop","asdfghjkl","zxcvbnm"].some(row=>Array.from({length:row.length-2},(_,i)=>row.slice(i,i+3)).some(p=>lower.includes(p)||lower.includes([...p].reverse().join("")))))patterns.push("Sequential or keyboard pattern");
 if(/(?:19|20)\d{2}/.test(lower))patterns.push("Year-like pattern");
 if(/password|admin|welcome|letmein|qwerty/.test(lower))patterns.push("Common word pattern");
 let score=Math.min(100,chars.length*5+Math.min(12,Object.values(types).filter(Boolean).length*3)-patterns.length*18);
 if(chars.length<8||common)score=Math.min(score,25);
 else if(chars.length<15||patterns.length)score=Math.min(score,69);
 if(patterns.length>=2||new Set(chars).size<=2)score=Math.min(score,35);
 score=Math.max(0,score);
 const strength=score<40?"Weak":score<75?"Medium":"Strong",suggestions=[];
 if(chars.length<15)suggestions.push("Use at least 15 characters or a longer unique passphrase.");
 if(common)suggestions.push("Choose a different password; this appears in the educational blocklist.");
 if(patterns.length)suggestions.push("Avoid predictable sequences, repetitions, common words and dates.");
 if(strength!=="Strong")suggestions.push("Use a password manager to generate a unique random password.");
 suggestions.push("Never reuse passwords; enable MFA where available.");
 return {length:chars.length,types,common,patterns,score,strength,suggestions};
}
if(typeof module!=='undefined')module.exports={analyzePassword};
