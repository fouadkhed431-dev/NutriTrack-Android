from pathlib import Path

root = Path(__file__).resolve().parent.parent
path = root / "app/src/main/assets/index.html"
s = path.read_text(encoding="utf-8")

ui_anchor = '<div class="card"><div class="cardhead"><h2>Create custom food</h2>'
ui = r'''<div class="card" id="dishBuilder">
<div class="cardhead"><h2>🍽️ Build a dish manually</h2><span class="small muted">Combine ingredients by grams</span></div>
<div class="field"><label>Dish name</label><input id="dishName" placeholder="e.g. Salad / سلطة خضار"></div>
<div class="field"><label>Search ingredient (Arabic or English)</label><input id="dishFoodSearch" placeholder="Cucumber / خيار" autocomplete="off"><div id="dishSuggestions" class="suggest"></div></div>
<div class="formgrid"><div class="field"><label>Quantity (grams)</label><input id="dishGrams" type="number" min="0.1" step="0.1" value="20"></div><div class="field" style="justify-content:end"><button class="soft" id="dishAddIngredient" type="button">＋ Add ingredient</button></div></div>
<div id="dishComponents"><div class="empty">No ingredients added yet.</div></div>
<div class="notice" id="dishTotals">Total weight: 0 g · 0 kcal</div>
<div class="formgrid"><div class="field"><label>Add to meal</label><select id="dishMeal"><option>Breakfast</option><option>Lunch</option><option>Dinner</option><option>Snack</option><option>Pre-workout</option><option>Post-workout</option></select></div><div class="field" style="justify-content:end"><button class="primary" id="dishSave" type="button">Save dish to food database</button></div></div>
<button class="soft" id="dishSaveAndAdd" type="button" style="width:100%">Save and add to diary</button>
<p class="small muted">Nutrition is calculated from each ingredient's per-100 g values. Saved dishes remain searchable and are included in backup and food-database export.</p>
</div>
'''
if 'id="dishBuilder"' not in s:
    if ui_anchor not in s:
        raise SystemExit("Dish builder UI insertion anchor missing")
    s = s.replace(ui_anchor, ui + ui_anchor, 1)

js_anchor = 'el("saveCustom").onclick=()=>{'
js = r'''
// Manual dish builder: component-based recipe, weighted nutrition, reusable as a food.
let dishSelectedFood=null,dishComponents=[];
function dishTotals(){
 const t={grams:0,kcal:0,protein:0,fat:0,carbs:0,sugar:0};
 dishComponents.forEach(x=>{t.grams+=num(x.grams);["kcal","protein","fat","carbs","sugar"].forEach(k=>t[k]+=num(x[k]));});
 return t;
}
function renderDishBuilder(){
 const host=el("dishComponents"),t=dishTotals();
 host.innerHTML=dishComponents.map((x,i)=>'<div class="listitem"><div style="flex:1;min-width:0"><b>'+esc(x.ar||x.name)+'</b><div class="tiny">'+fmt(x.grams)+' g · '+fmt(x.kcal)+' kcal · P '+fmt(x.protein)+' g · C '+fmt(x.carbs)+' g · F '+fmt(x.fat)+' g</div></div><button class="soft small" type="button" onclick="editDishComponent('+i+')">Edit</button><button class="remove" type="button" onclick="removeDishComponent('+i+')">×</button></div>').join("")||'<div class="empty">No ingredients added yet.</div>';
 el("dishTotals").textContent='Total weight: '+fmt(t.grams)+' g · '+fmt(t.kcal)+' kcal · Protein '+fmt(t.protein)+' g · Carbs '+fmt(t.carbs)+' g · Fat '+fmt(t.fat)+' g';
}
function addDishComponent(){
 if(!dishSelectedFood)return toast("Choose an ingredient from the suggestions");
 const g=num(el("dishGrams").value);if(g<=0)return toast("Enter a valid ingredient weight");
 const f=dishSelectedFood,part={name:f.name,ar:f.ar||"",grams:g};
 ["kcal","protein","fat","carbs","sugar"].forEach(k=>part[k]=rnd(num(f[k])*g/100));
 dishComponents.push(part);dishSelectedFood=null;el("dishFoodSearch").value="";el("dishGrams").value=20;el("dishSuggestions").style.display="none";renderDishBuilder();
}
el("dishFoodSearch").addEventListener("input",()=>{
 dishSelectedFood=null;const arr=searchFoods(el("dishFoodSearch").value);
 el("dishSuggestions").innerHTML=arr.map((f,i)=>'<button type="button" data-i="'+i+'">'+esc(f.ar||f.name)+'<small>'+esc(f.name)+' · '+fmt(f.kcal)+' kcal / 100 g</small></button>').join("");
 el("dishSuggestions").style.display=arr.length?"block":"none";
 el("dishSuggestions").querySelectorAll("button").forEach((b,i)=>b.onclick=()=>{dishSelectedFood=arr[i];el("dishFoodSearch").value=arr[i].ar||arr[i].name;el("dishSuggestions").style.display="none"});
});
el("dishAddIngredient").onclick=addDishComponent;
function removeDishComponent(i){dishComponents.splice(i,1);renderDishBuilder()}
function editDishComponent(i){const x=dishComponents[i];if(!x)return;const v=prompt("Ingredient weight in grams",x.grams);if(v===null)return;const g=num(v);if(g<=0)return toast("Enter a valid weight");const ratio=g/x.grams;x.grams=g;["kcal","protein","fat","carbs","sugar"].forEach(k=>x[k]=rnd(num(x[k])*ratio));renderDishBuilder()}
function makeDish(){
 const name=el("dishName").value.trim();if(!name)return toast("Enter a dish name");
 if(!dishComponents.length)return toast("Add at least one ingredient");
 if(state.customFoods.some(x=>x.source==="recipe"&&x.name.toLowerCase()===name.toLowerCase()))return toast("A saved dish with this name already exists");
 const t=dishTotals(),dish={id:"recipe_"+Date.now(),name,ar:"",source:"recipe",recipeItems:dishComponents.map(x=>({...x})),recipeWeight:rnd(t.grams),kcal:rnd(t.kcal*100/t.grams),protein:rnd(t.protein*100/t.grams),fat:rnd(t.fat*100/t.grams),carbs:rnd(t.carbs*100/t.grams),sugar:rnd(t.sugar*100/t.grams)};
 state.customFoods.push(dish);if(!save())return null;renderSettings();return dish;
}
el("dishSave").onclick=()=>{const f=makeDish();if(f)toast("Dish saved and searchable in Add food")};
el("dishSaveAndAdd").onclick=()=>{
 const f=makeDish();if(!f)return;
 const t=dishTotals();state.entries.push({id:"e_"+Date.now(),date:dateISO(),meal:el("dishMeal").value,name:f.name,ar:"",grams:t.grams,kcal:rnd(t.kcal),protein:rnd(t.protein),fat:rnd(t.fat),carbs:rnd(t.carbs),sugar:rnd(t.sugar),recipeItems:f.recipeItems.map(x=>({...x}))});
 if(!save())return;dishComponents=[];el("dishName").value="";renderDishBuilder();toast("Dish saved and added to diary");go("home");
};
renderDishBuilder();
'''
if 'function dishTotals()' not in s:
    if js_anchor not in s:
        raise SystemExit("Dish builder JS insertion anchor missing")
    s = s.replace(js_anchor, js + "\n" + js_anchor, 1)

path.write_text(s, encoding="utf-8")
print("Manual dish builder patch applied")
