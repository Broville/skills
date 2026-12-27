// Optional native fixture QA. Requires an already approved Playwright + Chromium.
// Local synthetic example only; no network or project permissions used.
"use strict";
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const { pathToFileURL } = require("node:url");
const path = require("node:path");
const assert = require("node:assert/strict");
const target = pathToFileURL(path.join(__dirname,"actionable-response-fixture.html")).href;

(async()=>{
  const browser=await chromium.launch(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{});
  try {
    for(const [width,height,touch] of [[1280,900,false],[820,1180,true],[390,844,true]]){
      const context=await browser.newContext({viewport:{width,height},hasTouch:touch,isMobile:touch,deviceScaleFactor:1});
      try {
        // Block all non-local acquisition; the fixture must never request outside resources.
        let external=0;await context.route(/^https?:/,r=>{external++;return r.abort();});
        const p=await context.newPage(),errors=[];p.on("pageerror",e=>errors.push(e.message));
        await p.goto(target);
        const all=await p.evaluate(()=>JSON.stringify(responseFixture.originals));
        const choice=p.locator("#choice"),text=p.locator("#text"),legacy=p.locator("#legacy");
        const send=e=>e.getByRole("button",{name:"Send Response"});
        const compact=choice.getByRole("radio",{name:/Compact List/}),grid=choice.getByRole("radio",{name:"Card Grid"});
        assert.equal(await compact.isChecked(),false);
        assert.equal(await grid.isChecked(),false);
        assert.equal(await send(choice).isDisabled(),true);
        await choice.evaluate(f=>f.querySelector("form").dispatchEvent(new Event("submit",{cancelable:true})));
        assert.equal(await p.evaluate(()=>responseFixture.receipts().length),0);
        const question=await choice.locator("legend").boundingBox(),option=await choice.locator(".option").first().boundingBox(),details=await choice.locator("summary").boundingBox();
        assert.ok(question.y+question.height<=option.y&&details.y>option.y);
        assert.ok(option.height>=44);assert.equal(await choice.locator("details").getAttribute("open"),null);
        const activate=el=>touch?el.tap():el.click();
        if(touch) await activate(grid);else {await compact.focus();await p.keyboard.press("Space");await p.keyboard.press("ArrowDown");}
        assert.equal(await grid.isChecked(),true);assert.equal(await compact.isChecked(),false);assert.equal(await send(choice).isEnabled(),true);
        await p.evaluate(()=>responseFixture.failNext("response-demo-choice-1"));
        await activate(send(choice));
        assert.match(await choice.getByRole("status").innerText(),/Not Sent/);
        assert.equal(await grid.isChecked(),true);
        assert.equal(await p.evaluate(()=>responseFixture.receipts().length),0);
        await activate(send(choice));
        assert.equal(await send(choice).isDisabled(),true);
        let records=await p.evaluate(()=>responseFixture.receipts());
        assert.deepEqual(records[0].answer,{optionId:"layout-grid",label:"Card Grid"});
        assert.equal(records[0].type,"response");
        assert.equal(records[0].requestId,"response-demo-choice-1");
        await choice.evaluate(f=>f.querySelector("form").dispatchEvent(new Event("submit",{cancelable:true})));
        assert.equal(await p.evaluate(()=>responseFixture.receipts().length),1);
        const free=text.getByLabel("Response",{exact:true});
        await free.fill("  ");assert.equal(await send(text).isDisabled(),true);
        const exact="  Keep this exact wording.\nSecond line.  ";
        await free.fill(exact);assert.equal(await send(text).isEnabled(),true);
        await activate(send(text));
        records=await p.evaluate(()=>responseFixture.receipts());
        assert.equal(records[1].answer.text,exact);assert.equal(records[1].type,"response");
        assert.equal(await legacy.getByRole("radio").count(),0);
        assert.equal(await legacy.getByRole("heading").innerText(),"What should be clearer on this screen?");
        await legacy.getByLabel("Free-Text Response").fill("Legacy response");
        await p.evaluate(()=>responseFixture.supersede("response-demo-legacy-1"));
        assert.equal(await send(legacy).isDisabled(),true);
        assert.match(await legacy.getByRole("status").innerText(),/Replaced/);
        assert.equal(await legacy.getByLabel("Free-Text Response").inputValue(),"Legacy response");
        await legacy.evaluate(f=>f.querySelector("form").dispatchEvent(new Event("submit",{cancelable:true})));
        assert.equal(await p.evaluate(()=>responseFixture.receipts().length),2);
        assert.equal(await p.evaluate(()=>JSON.stringify(responseFixture.originals)),all);
        // Fresh context proves the non-superseded legacy free-text path, not an invented choice.
        await p.reload();
        await p.locator("#legacy").getByLabel("Free-Text Response").fill("  Original answer  ");
        await activate(send(p.locator("#legacy")));
        assert.deepEqual(await p.evaluate(()=>responseFixture.receipts()[0].answer),{text:"  Original answer  "});
        assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
        assert.equal(external,0);assert.deepEqual(errors,[]);
        console.log("PASS native response fixture",width,height,touch?"touch":"keyboard/pointer","exact choice/text, no default, failure/retry, stale, legacy, no approval or network");
        if(process.env.SCREENSHOT_DIR){
          await p.reload();await p.screenshot({path:path.join(process.env.SCREENSHOT_DIR,`response-${width}.png`),fullPage:true});
        }
      } finally {await context.close();}
    }
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
