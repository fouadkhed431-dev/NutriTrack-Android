const fs=require('fs');
const s=fs.readFileSync('app/src/main/assets/index.html','utf8');
for (const marker of ['id="dishBuilder"','id="dishFoodSearch"','id="dishGrams"','id="dishComponents"','id="dishTotals"','function dishTotals()','function makeDish()','dishSaveAndAdd','recipeItems','state.customFoods.push(dish)']) {
 if(!s.includes(marker)) throw new Error('Missing manual dish builder feature: '+marker);
}
console.log('Manual dish builder regression checks passed');
