let servings = 2;

const servingCountEl = document.getElementById("servingCount");
const decreaseBtn = document.getElementById("decrease");
const increaseBtn = document.getElementById("increase");
const getRecipeBtn = document.getElementById("getRecipeBtn");
const ingredientsInput = document.getElementById("ingredients");
const loadingEl = document.getElementById("loading");
const errorEl = document.getElementById("error");
const resultEl = document.getElementById("result");

decreaseBtn.addEventListener("click", () => {
  if (servings > 1) {
    servings--;
    servingCountEl.textContent = servings;
  }
});

increaseBtn.addEventListener("click", () => {
  servings++;
  servingCountEl.textContent = servings;
});

getRecipeBtn.addEventListener("click", async () => {
  const ingredients = ingredientsInput.value.trim();

  errorEl.classList.add("hidden");
  resultEl.classList.add("hidden");

  if (!ingredients) {
    errorEl.textContent = "Please enter some ingredients or a dish name.";
    errorEl.classList.remove("hidden");
    return;
  }

  loadingEl.classList.remove("hidden");
  getRecipeBtn.disabled = true;

  try {
    const response = await fetch("/recipe", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ingredients, servings })
    });

    const data = await response.json();
    loadingEl.classList.add("hidden");
    getRecipeBtn.disabled = false;

    if (!response.ok) {
      errorEl.textContent = data.error || "Something went wrong.";
      errorEl.classList.remove("hidden");
      return;
    }

    document.getElementById("recipeTitle").textContent = data.title;

    const ingredientList = document.getElementById("ingredientList");
    ingredientList.innerHTML = "";
    data.ingredients.forEach(ing => {
      const li = document.createElement("li");
      li.textContent = `${ing.amount} - ${ing.name}`;
      ingredientList.appendChild(li);
    });

    const stepsList = document.getElementById("stepsList");
    stepsList.innerHTML = "";
    data.steps.forEach(step => {
      const li = document.createElement("li");
      li.textContent = step;
      stepsList.appendChild(li);
    });

    resultEl.classList.remove("hidden");
  } catch (err) {
    loadingEl.classList.add("hidden");
    getRecipeBtn.disabled = false;
    errorEl.textContent = "Could not connect to server.";
    errorEl.classList.remove("hidden");
  }
});
