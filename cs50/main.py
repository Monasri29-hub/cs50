import asyncio
import os
import json
from playwright.async_api import async_playwright
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL_ID = "gemini-3.1-flash-lite-preview"

async def run_agent(goal, start_url, socketio=None):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, args=["--disable-blink-features=AutomationControlled"])
        context = await browser.new_context()
        page = await context.new_page()
        
        # 1. Faster Navigation: 'commit' means we move as soon as the page begins loading
        print(f"🚀 Navigating to {start_url}...")
        await page.goto(start_url, wait_until="commit")
        
        if socketio: socketio.emit('status', {'msg': f"🚀 Goal: {goal}"})

        for step in range(1, 6): # Reduced to 5 steps for speed
            # 2. Faster Waiting: Don't wait for ads/trackers
            try:
                await page.wait_for_load_state("domcontentloaded", timeout=5000)
            except:
                pass 
            
            await asyncio.sleep(0.5) 

            # 3. Keyword-Focused Extraction: Only send the most relevant elements
            # We look specifically for content headers and data tables
            elements = await page.query_selector_all("button, a, input, h1, h2, .infobox, .vcard")
            elements_data = []
            valid_elements = []
            
            # KEYWORDS from your goal to prioritize
            keywords = goal.lower().split()
            
            counter = 0
            for el in elements:
                if await el.is_visible():
                    raw_text = await el.inner_text()
                    text = raw_text.strip() if raw_text else ""
                    
                    # Highlight elements that match your prompt keywords
                    is_priority = any(k in text.lower() for k in keywords if len(k) > 3)
                    
                    if text or await el.get_attribute("type") == "text":
                        prefix = "⭐ " if is_priority else ""
                        info = f"ID {counter}: {prefix}[{await el.evaluate('el => el.tagName')}] '{text[:50]}'"
                        elements_data.append(info)
                        valid_elements.append(el)
                        counter += 1
                if counter >= 15: break # ULTRA-FAST: Only send top 15 results

            elements_text = "\n".join(elements_data)

            prompt = f"""
            GOAL: {goal}
            KEYWORDS TO FIND: {keywords}
            VISIBLE ELEMENTS:
            {elements_text}

            INSTRUCTIONS:
            1. Look at the '⭐' elements first—they match your keywords.
            2. If the answer (e.g. Designer name or Date) is in the list, respond with 'finish'.
            3. If not, click the most relevant link to find them.
            4. Respond ONLY in JSON: {{"reasoning": "...", "action": "click"|"type"|"finish", "id": 0, "text": ""}}
            """

            try:
                response = client.models.generate_content(model=MODEL_ID, contents=prompt)
                res_text = response.text.replace("```json", "").replace("```", "").strip()
                decision = json.loads(res_text)
                
                # Check for "Self-Correction": Did the AI actually find the facts?
                if decision['action'] == 'finish':
                    final_facts = decision['reasoning']
                    print(f"🏆 FINAL DATA: {final_facts}")
                    if socketio: socketio.emit('status', {'msg': f"🏆 {final_facts}"})
                    break

                # Execute
                target_id = int(decision['id'])
                target_el = valid_elements[target_id]
                
                print(f"🤖 {decision['reasoning']}")
                if socketio: socketio.emit('status', {'msg': f"🤖 Step {step}: {decision['reasoning']}"})

                if decision['action'] == "click":
                    await target_el.click()
                elif decision['action'] == "type":
                    await target_el.fill(decision['text'])
                    await page.keyboard.press("Enter")

            except Exception as e:
                print(f"⚠️ Step Error: {e}")
                continue

        print("✅ Process Complete.")
        if socketio: socketio.emit('status', {'msg': "✅ Process Complete."})
        await asyncio.sleep(2)
        await browser.close()