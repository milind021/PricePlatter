import asyncio
import re
from droidrun import DroidAgent, DroidrunConfig, LLMProfile, AgentConfig
from dotenv import load_dotenv
from pydantic import BaseModel, Field

def getProfile():
    return {
        "manager": LLMProfile(
            provider="GoogleGenAI",
            model="models/gemini-2.5-flash",
            temperature=0.2,
            kwargs={},
        ),
        "executor": LLMProfile(
            provider="GoogleGenAI",
            model="models/gemini-2.5-flash",
            temperature=0.1,
            kwargs={},
        ),
        "codeact": LLMProfile(
            provider="GoogleGenAI",
            model="models/gemini-2.5-flash",
            temperature=0.2,
            kwargs={},
        ),
        "text_manipulator": LLMProfile(
            provider="GoogleGenAI",
            model="models/gemini-2.5-flash",
            temperature=0.3,
            kwargs={},
        ),
        "app_opener": LLMProfile(
            provider="GoogleGenAI",
            model="models/gemini-2.5-flash",
            temperature=0.0,
            kwargs={},
        ),
        "scripter": LLMProfile(
            provider="GoogleGenAI",
            model="models/gemini-2.5-flash",
            temperature=0.1,
            kwargs={},
        ),
        "structured_output": LLMProfile(
            provider="GoogleGenAI",
            model="models/gemini-2.5-flash",
            temperature=0.0,
            kwargs={},
        ),
    }

class Output(BaseModel):
    item_name: str = Field("The name of the food item")
    price: float = Field("The price of the food item")

def extract_output(result, app_name=""):
    """Extract item_name and price from result object"""
    try:
        if hasattr(result, 'output') and result.output:
            return result.output.item_name, result.output.price
        
        if hasattr(result, 'reason') and result.reason:
            reason_str = str(result.reason)
            if 'item_name:' in reason_str and 'price:' in reason_str:
                import re
                item_match = re.search(r'item_name:\s*([^,]+)', reason_str)
                price_match = re.search(r'price:\s*[₹$]?\s*([\d.]+)', reason_str)
                if item_match and price_match:
                    item_name = item_match.group(1).strip().strip("'\"")
                    price = float(price_match.group(1))
                    return item_name, price
        
        return None, None
    except Exception as e:
        print(f"Error extracting output for {app_name}: {e}")
        return None, None
    

async def main():
    load_dotenv()
    
    config = DroidrunConfig(
        llm_profiles=getProfile(),
        agent=AgentConfig(
            max_steps=15,
            reasoning=False
        )
    )

    
    print("\n" + "😋"*35)
    print("🍔 Welcome to Food Ordering Bot 🍔".center(70))
    print("Your Smart Food Comparison Assistant".center(70))
    print("😋"*35 + "\n")
    
    
    print("Let's find the best deal for your meal! 😋\n")
    food_choice = input("📍 What kind of food would you like to order? ").strip()
    
    
    outlet_choice = input("🏪 Which restaurant or outlet do you prefer? ").strip()
    
    print("\n" + "⏳"*35)
    print("🔄 Searching across all platforms for the best prices...")
    print("⏳"*35 + "\n")



    
    print(f"🚀 Checking SWIGGY for deals...")

    agent_swiggy = DroidAgent(
        goal=f"DO NOT EVER CLICK BACK. NEVER CLICK BACK. NEVER GO BACK. AT EVERY STEP WAIT FOR THE PAGE TO LOAD COMPLETELY AND THEN TRY TO EXECUTE THE NEXT STEP. WAIT FOR A WHILE IF STUCK ON AN OVERLAY SCREEN. open swiggy, click on element with index '53' type {outlet_choice}, open {outlet_choice},wait for 2 seconds and then again click on {outlet_choice} from result to land on outlet home page, click on element with index '24' (if you cant locate element with index '24', click on the search bar), type {food_choice}, find the FIRST item ONLY, extract and return the item name and its price. If there are multiple items with the same name, select and return only ONE item, do not add prices",
        config=config,
        output_model=Output
    )
    
    result_swiggy = await agent_swiggy.run()
    print(f"   ✅ SWIGGY scan complete!")




    
    print("🚀 Checking ZOMATO for deals...")
    
    agent_zomato = DroidAgent(
        goal=f"DO NOT EVER CLICK BACK. NEVER CLICK BACK. NEVER GO BACK. AT EVERY STEP WAIT FOR THE PAGE TO LOAD COMPLETELY AND THEN TRY TO EXECUTE THE NEXT STEP. WAIT FOR A WHILE IF STUCK ON AN OVERLAY SCREEN. open zomato, click on element with index '20' type {outlet_choice}, open {outlet_choice},wait for 2 seconds and then again click on {outlet_choice} from result to land on outlet home page, click on element with index '32', type {food_choice}, find the FIRST item ONLY, extract and return the item name and its price. If there are multiple items with the same name, select and return only ONE item, do not add prices",
        config=config,
        output_model=Output
    )
    
    result_zomato = await agent_zomato.run()
    print("   ✅ ZOMATO scan complete!")

    
    print("🚀 Checking MAGICPIN for deals...")
    
    agent_magicpin = DroidAgent(
        goal=f"DO NOT EVER CLICK BACK. NEVER CLICK BACK. NEVER GO BACK. AT EVERY STEP WAIT FOR THE PAGE TO LOAD COMPLETELY AND THEN TRY TO EXECUTE THE NEXT STEP. WAIT FOR A WHILE IF STUCK ON AN OVERLAY SCREEN. open magicpin, wait for the app to fully open and the homepage ui to load, click on element with index '9' type {outlet_choice}, open {outlet_choice}, wait for 2 seconds and then again click on {outlet_choice} from result to land on outlet home page, locate on search bar (element index '44')and click on it (do not scroll, if you cant locate search bar try again) then type {food_choice}, find the FIRST item ONLY, extract and return the item name and its price. If there are multiple items with the same name, select and return only ONE item, do not add prices",
        config=config,
        output_model=Output
    )

    result_magicpin = await agent_magicpin.run()
    print("   ✅ MAGICPIN scan complete!")

    
    print("\n" + "💎"*35)
    print("💰 PRICE COMPARISON 💰".center(70))
    print(f"Searching for: {food_choice.upper()} at {outlet_choice.upper()}".center(70))
    print("💎"*35)
    print(f"\n{'Platform':<15} {'Item Name':<30} {'Price (₹)':<15}")
    print("-"*70)
    
    results = []
    
    item_name, price = extract_output(result_swiggy, "SWIGGY")
    if item_name is not None and price is not None:
        print(f"{'🍕 SWIGGY':<15} {str(item_name):<30} ₹{str(price):<14}")
        results.append(("SWIGGY", item_name, price))
    
    item_name, price = extract_output(result_zomato, "ZOMATO")
    if item_name is not None and price is not None:
        print(f"{'🍜 ZOMATO':<15} {str(item_name):<30} ₹{str(price):<14}")
        results.append(("ZOMATO", item_name, price))
    
    item_name, price = extract_output(result_magicpin, "MAGICPIN")
    if item_name is not None and price is not None:
        print(f"{'🎁 MAGICPIN':<15} {str(item_name):<30} ₹{str(price):<14}")
        results.append(("MAGICPIN", item_name, price))
    
    print("-"*70)

    
    if results:
        cheapest = min(results, key=lambda x: x[2])
        print(f"\n🌟 BEST DEAL FOUND! 🌟".center(70))
        print(f"{cheapest[0]} has the best price at ₹{cheapest[2]}".center(70))
        print("-"*70)
        print()
        print("Summary:")
        for platform, item, price in results:
            note = ""
            if platform == cheapest[0]:
                note = " (Best)"
            print(f" - {platform}: {item} — ₹{price}{note}")
        print()
        print("Agent finished: price comparison complete. You can now open the preferred app to place the order manually.")
    else:
        print("\n⚠️ No items found! Please check your search terms and try again.")

    print("\n" + "🎊"*35)
    print("Thanks for using Food Ordering Bot! 😊".center(70))
    print("Save money, eat better! 🍽️".center(70))
    print("🎊"*35 + "\n")

if __name__ == "__main__":
    asyncio.run(main())
