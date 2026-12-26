document.addEventListener("DOMContentLoaded", () => {
  const activitiesList = document.getElementById("activities-list");
  const activitySelect = document.getElementById("activity");
  const signupForm = document.getElementById("signup-form");
  const messageDiv = document.getElementById("message");

  function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, (character) => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    })[character]);
  }

  // Function to fetch activities from API
  async function fetchActivities() {
    try {
      const response = await fetch("/activities", { cache: "no-store" });
      const activities = await response.json();

      // Clear loading message
      activitiesList.innerHTML = "";
      activitySelect.querySelectorAll("option:not([value=''])").forEach((option) => option.remove());

      // Populate activities list
      Object.entries(activities).forEach(([name, details]) => {
        const activityCard = document.createElement("div");
        activityCard.className = "activity-card";

        const spotsLeft = details.max_participants - details.participants.length;
        const participants = details.participants.length
          ? `<div class="participants-list">${details.participants.map((participant) => `
              <div class="participant-row">
                <span>${escapeHtml(participant)}</span>
                <button type="button" class="delete-participant" data-activity="${escapeHtml(name)}" data-email="${escapeHtml(participant)}" title="Cancelar inscrição" aria-label="Cancelar inscrição de ${escapeHtml(participant)}">Excluir</button>
              </div>`).join("")}</div>`
          : "<p>Ninguém inscrito ainda.</p>";

        activityCard.innerHTML = `
          <h4>${escapeHtml(name)}</h4>
          <p>${escapeHtml(details.description)}</p>
          <p><strong>Horário:</strong> ${escapeHtml(details.schedule)}</p>
          <p><strong>Disponibilidade:</strong> ${spotsLeft} vaga(s) restantes</p>
          <p><strong>Participantes inscritos:</strong></p>
          ${participants}
        `;

        activitiesList.appendChild(activityCard);

        activityCard.querySelectorAll(".delete-participant").forEach((button) => {
          button.addEventListener("click", async () => {
            const activityName = button.dataset.activity;
            const participantEmail = button.dataset.email;

            try {
              const response = await fetch(
                `/activities/${encodeURIComponent(activityName)}/signup?email=${encodeURIComponent(participantEmail)}`,
                { method: "DELETE" }
              );
              const result = await response.json();

              messageDiv.textContent = response.ok
                ? "Inscrição cancelada com sucesso."
                : result.detail || "Não foi possível cancelar a inscrição.";
              messageDiv.className = response.ok ? "success" : "error";
              messageDiv.classList.remove("hidden");

              if (response.ok) {
                await fetchActivities();
              }
            } catch (error) {
              messageDiv.textContent = "Não foi possível cancelar a inscrição.";
              messageDiv.className = "error";
              messageDiv.classList.remove("hidden");
              console.error("Erro ao cancelar inscrição:", error);
            }
          });
        });

        // Add option to select dropdown
        const option = document.createElement("option");
        option.value = name;
        option.textContent = name;
        activitySelect.appendChild(option);
      });
    } catch (error) {
      activitiesList.innerHTML = "<p>Não foi possível carregar as atividades. Tente novamente mais tarde.</p>";
      console.error("Error fetching activities:", error);
    }
  }

  // Handle form submission
  signupForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const email = document.getElementById("email").value;
    const activity = document.getElementById("activity").value;

    try {
      const response = await fetch(
        `/activities/${encodeURIComponent(activity)}/signup?email=${encodeURIComponent(email)}`,
        {
          method: "POST",
        }
      );

      const result = await response.json();

      if (response.ok) {
        messageDiv.textContent = "Inscrição realizada com sucesso.";
        messageDiv.className = "success";
        signupForm.reset();
        await fetchActivities();
      } else {
        messageDiv.textContent = result.detail || "Ocorreu um erro";
        messageDiv.className = "error";
      }

      messageDiv.classList.remove("hidden");

      // Hide message after 5 seconds
      setTimeout(() => {
        messageDiv.classList.add("hidden");
      }, 5000);
    } catch (error) {
      messageDiv.textContent = "Não foi possível realizar a inscrição. Tente novamente.";
      messageDiv.className = "error";
      messageDiv.classList.remove("hidden");
      console.error("Error signing up:", error);
    }
  });

  // Initialize app
  fetchActivities();
});
