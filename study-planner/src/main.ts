import "./style.css";

const app = document.querySelector("#app");

if (app) {
  app.innerHTML = `
    <div class="container">
      <h1>Study Planner</h1>

      <input type="file" id="fileInput" multiple />

      <ul id="fileList"></ul>

      <button id="generateBtn">
        Generar plan
      </button>
    </div>
  `;

  const input = document.getElementById("fileInput") as HTMLInputElement;
  const fileList = document.getElementById("fileList")!;
  const button = document.getElementById("generateBtn")!;

  let files: File[] = [];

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

  button.addEventListener("click", async () => {
    if (files.length === 0) {
      alert("Sube al menos un archivo");
      return;
    }

    const formData = new FormData();

    files.forEach((file) => {
      formData.append("files", file);
    });

    try {
      const response = await fetch("http://127.0.0.1:8000/process", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      console.log(data);

      alert(JSON.stringify(data, null, 2));
    } catch (error) {
      console.error(error);

      alert("Error conectando con backend");
    }
  });
}
