import "./style.css";

const app = document.querySelector("#app");

let currentStudyPlan: any = null;

if (app) {
  app.innerHTML = `
    <div class="container">
      <h1>📚 Study Planner</h1>
      <p class="subtitle">
        Generate intelligent study schedules from PDFs,
        Markdown notes and text files.
      </p>
      <!-- FILES -->
      <input type="file" id="fileInput" multiple />

      <ul id="fileList"></ul>

      <!-- USER CONSTRAINTS -->
      <textarea
        id="constraintsInput"
        placeholder="Ej: Quiero estudiar de lunes a viernes a las 15:00 empezando el sábado"
        rows="4"
        style="width:100%; margin-top:10px;"
      ></textarea>

      <!-- BUTTONS -->
      <div class="buttons">
        <button id="generateBtn">
          Generar plan
        </button>

        <button id="syncBtn">
          Sync Google Calendar
        </button>
      </div>

      <div id="status"></div>

      <div id="studyPlanContainer"></div>
    </div>
  `;

  // -----------------------------
  // ELEMENTS
  // -----------------------------

  const input = document.getElementById("fileInput") as HTMLInputElement;
  const fileList = document.getElementById("fileList")!;
  const generateBtn = document.getElementById("generateBtn")!;
  const syncBtn = document.getElementById("syncBtn")!;
  const status = document.getElementById("status")!;
  const studyPlanContainer = document.getElementById("studyPlanContainer")!;
  const constraintsInput = document.getElementById("constraintsInput") as HTMLTextAreaElement;

  let files: File[] = [];

  // -----------------------------
  // FILE INPUT
  // -----------------------------

  input.addEventListener("change", (e) => {
    const target = e.target as HTMLInputElement;

    if (!target.files) return;

    files = Array.from(target.files);

    fileList.innerHTML = "";

    files.forEach((file) => {
      const li = document.createElement("li");
      li.textContent = file.name;
      fileList.appendChild(li);
    });
  });

  // -----------------------------
  // GENERATE PLAN
  // -----------------------------

  generateBtn.addEventListener("click", async () => {
    if (files.length === 0) {
      alert("Sube al menos un archivo");
      return;
    }

    const formData = new FormData();

    // files
    files.forEach((file) => {
      formData.append("files", file);
    });

    // constraints (NEW)
    const constraints = constraintsInput.value;

    if (constraints) {
      formData.append("constraints", constraints);
    }

    status.innerHTML = "⏳ Generando study plan...";

    try {
      const response = await fetch("http://127.0.0.1:8000/process", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      console.log(data);

      currentStudyPlan = data.calendar; // 👈 ahora usas calendario final

      renderStudyPlan(data.calendar);

      status.innerHTML = "✅ Study plan generado";
    } catch (error) {
      console.error(error);
      status.innerHTML = "❌ Error conectando con backend";
    }
  });

  // -----------------------------
  // GOOGLE SYNC
  // -----------------------------

  syncBtn.addEventListener("click", async () => {
    if (!currentStudyPlan) {
      alert("Primero genera un study plan");
      return;
    }

    status.innerHTML = "📅 Sincronizando...";

    try {
      const response = await fetch("http://127.0.0.1:8000/sync-calendar", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          calendar: currentStudyPlan.calendar,
        }),
      });

      const data = await response.json();

      console.log(data);

      status.innerHTML = "✅ Sync completado";
    } catch (error) {
      console.error(error);
      status.innerHTML = "❌ Error en sync";
    }
  });

  // -----------------------------
  // RENDER
  // -----------------------------

  function renderStudyPlan(plan: any) {
    studyPlanContainer.innerHTML = "";

    if (!plan || !plan.calendar) {
      studyPlanContainer.innerHTML = "<p>No hay plan.</p>";
      return;
    }

    plan.calendar.forEach((item: any) => {
      const card = document.createElement("div");

      card.className = "study-card";

      card.innerHTML = `
        <h3>📅 ${item.datetime}</h3>

        <div class="section">
          <h4>📚 Topics</h4>
          <ul>
            ${item.topics.map((t: string) => `<li>${t}</li>`).join("")}
          </ul>
        </div>
      `;

      studyPlanContainer.appendChild(card);
    });
  }
}