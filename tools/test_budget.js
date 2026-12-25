// Checks that assets/budget.js and tools/budget_data.py give the same totals. Run: node tools/test_budget.js
const {execFileSync}=require("child_process"),calc=require("../assets/budget.js");
const py=`import sys,json,random;sys.path.insert(0,"tools")
from budget_data import *
random.seed(1);R=random.choice;o=[]
for _ in range(3000):
    a=dict(who=R(["lk","fx"]),days=random.randint(1,60),people=random.randint(1,30),stay=R(STAY)["k"],food=R(FOOD)["k"],move=R(MOVE)["k"],pace=R(PACE)["k"],acts=random.sample([x["k"] for x in ACTS],random.randint(0,len(ACTS))))
    o.append([a,total(**a)])
print(json.dumps([DATA,o]))`;
const [D,L]=JSON.parse(execFileSync("python3",["-c",py],{maxBuffer:1e8}));let bad=0;
for(const [s,want] of L){const r=calc(D,s);for(const k in want)if(Math.abs(r[k]-want[k])>.01){bad++;if(bad<4)console.log(k,r[k],want[k],s)}}
console.log(bad?`${bad} differences`:`OK: ${L.length} trips agree`);process.exit(bad?1:0);
