#!/usr/bin/env python3
"""Generate _t1.html / _t2.html: index.html with a controllable clock plus a test driver.

The app reads wall time through Date.now() and new Date(), so both are swapped for a fake
whose value we advance by hand. That makes midnight crossings and long pauses testable in
milliseconds instead of hours.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = (ROOT / "index.html").read_text()


def clock_stub(y, mo, d, h, mi):
    return """<script>
(function(){
  var RealDate = Date;
  window.FAKE = new RealDate(%d,%d,%d,%d,%d,0).getTime();
  function FakeDate(){
    if (arguments.length === 0) return new RealDate(window.FAKE);
    return new (Function.prototype.bind.apply(RealDate,[null].concat([].slice.call(arguments))))();
  }
  FakeDate.now = function(){ return window.FAKE; };
  FakeDate.parse = RealDate.parse; FakeDate.UTC = RealDate.UTC;
  FakeDate.prototype = RealDate.prototype;
  window.Date = FakeDate;
  localStorage.removeItem("nyfe-timer-v1");
%s
})();
</script>""" % (y, mo, d, h, mi, "")


PRESEED = """<script>
(function(){
  var t = window.FAKE - (83*60*1000);
  localStorage.setItem("nyfe-timer-v1", JSON.stringify({
    entries: [],
    active: { startedAt: t, accumulatedMs: 0, label: "Deep work", firstStart: t }
  }));
})();
</script>"""

DRIVER1 = """<script>
var OUT=[];
function log(n,ok,d){ OUT.push((ok?"PASS  ":"FAIL  ")+n+(d?"   "+d:"")); }
function st(){ return JSON.parse(localStorage.getItem("nyfe-timer-v1")); }
setTimeout(function(){
  // session running from 23:30 to 00:15 must land 30m on Aug 2 and 15m on Aug 3
  document.getElementById("label").value="Night work";
  document.getElementById("btn-main").click();
  window.FAKE += 45*60*1000;
  document.getElementById("btn-save").click();
  var e=st().entries.slice().sort(function(a,b){return a.date.localeCompare(b.date)});
  log("split across midnight -> 2 entries", e.length===2, JSON.stringify(e.map(function(x){return [x.date,x.seconds]})));
  log("Aug 2 gets 30m", e[0]&&e[0].date==="2026-08-02"&&Math.abs(e[0].seconds-1800)<=2);
  log("Aug 3 gets 15m", e[1]&&e[1].date==="2026-08-03"&&Math.abs(e[1].seconds-900)<=2);
  log("total preserved (2700s)", Math.abs(e.reduce(function(a,x){return a+x.seconds},0)-2700)<=2);
  log("label carried", e[0]&&e[0].label==="Night work");
  log("timer cleared after save", st().active===null);

  // 10m run, 1h paused, 5m run  ->  15m logged
  document.getElementById("label").value="";
  document.getElementById("btn-main").click();
  window.FAKE += 10*60*1000;
  document.getElementById("btn-main").click();
  window.FAKE += 60*60*1000;
  document.getElementById("btn-main").click();
  window.FAKE += 5*60*1000;
  document.getElementById("btn-save").click();
  var all=st().entries, last=all[all.length-1];
  log("pause excludes idle time (900s)", Math.abs(last.seconds-900)<=2, last.seconds+"s");
  log("entries persisted to localStorage", st().entries.length===3);

  var cases=[["1h 30m",5400],["90m",5400],["1:30",5400],["0:45:30",2730],["45",2700],["2h",7200],["30s",30]];
  var before=st().entries.length;
  cases.forEach(function(c,i){
    document.getElementById("add-name").value="case"+i;
    document.getElementById("add-dur").value=c[0];
    document.getElementById("add-btn").click();
  });
  var added=st().entries.slice(before);
  log("duration parsing (7 formats)",
      added.length===cases.length && cases.every(function(c,i){return added[i]&&added[i].seconds===c[1];}),
      added.map(function(a){return a.seconds}).join(","));

  var cell=document.querySelector('.day[data-k="2026-08-20"]'); if(cell) cell.click();
  document.getElementById("add-name").value="future day";
  document.getElementById("add-dur").value="2h";
  document.getElementById("add-btn").click();
  var f=st().entries.filter(function(x){return x.label==="future day"})[0];
  log("manual add uses selected date", !!f&&f.date==="2026-08-20", f?f.date:"-");

  var n0=st().entries.length;
  document.getElementById("add-dur").value="banana";
  document.getElementById("add-btn").click();
  log("rejects unparseable duration", st().entries.length===n0);

  var pre=document.createElement("pre"); pre.id="results"; pre.textContent=OUT.join("\\n");
  document.body.appendChild(pre);
},200);
</script>"""

DRIVER2 = """<script>
setTimeout(function(){
  var out=[];
  function log(n,ok,d){ out.push((ok?"PASS  ":"FAIL  ")+n+(d?"   "+d:"")); }
  var clock=document.getElementById("clock").textContent;
  log("running timer resumes after reload", clock.indexOf("1:23:00")===0, "clock="+clock);
  log("label restored", document.getElementById("label").value==="Deep work");
  log("shows as running", document.getElementById("btn-main").textContent==="Pause");
  log("today stat counts live time", document.getElementById("s-today").textContent==="1h 23m",
      document.getElementById("s-today").textContent);
  document.getElementById("btn-save").click();
  var e=JSON.parse(localStorage.getItem("nyfe-timer-v1")).entries[0];
  log("saves resumed session to right date", !!e&&e.date==="2026-08-03"&&Math.abs(e.seconds-4980)<=2,
      e?e.date+" "+e.seconds+"s":"none");
  var pre=document.createElement("pre"); pre.id="results"; pre.textContent=out.join("\\n");
  document.body.appendChild(pre);
},250);
</script>"""


def build(name, head, driver):
    out = SRC.replace('<div class="wrap">', head + '\n<div class="wrap">', 1)
    out = out.replace("</body>", driver + "\n</body>", 1)
    (ROOT / name).write_text(out)


# Aug 2 2026, 23:30 local — half an hour before midnight
build("_t1.html", clock_stub(2026, 7, 2, 23, 30), DRIVER1)
# Aug 3 2026, 14:00 local, with a timer that was started 1h23m ago and never saved
build("_t2.html", clock_stub(2026, 7, 3, 14, 0) + PRESEED, DRIVER2)
print("built _t1.html, _t2.html")
