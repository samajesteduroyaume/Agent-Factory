document.addEventListener("DOMContentLoaded", () => {
  const statAgents = document.getElementById("stat-agents");
  const statClusters = document.getElementById("stat-clusters");
  const statCache = document.getElementById("stat-cache");
  const statTokens = document.getElementById("stat-tokens");
  const agentsContainer = document.getElementById("agents-container");
  const clustersContainer = document.getElementById("clusters-container");
  const btnRefresh = document.getElementById("btn-refresh");
  const btnTrigger = document.getElementById("btn-trigger-cycle");
  const routingForm = document.getElementById("routing-form");
  const promptInput = document.getElementById("prompt-input");
  const resultBox = document.getElementById("result-box");
  const resultJson = document.getElementById("result-json");
  const resultBadge = document.getElementById("result-source-badge");
  const resultLatency = document.getElementById("result-latency");

  // Load Dashboard Data
  async function loadOverview() {
    try {
      const res = await fetch("/api/overview");
      if (!res.ok) throw new Error("Erreur réseau");
      const data = await res.json();

      // Update counters
      statAgents.textContent = data.active_subagents_count;
      statClusters.textContent = data.discovered_clusters_count;
      statCache.textContent = data.cached_entries;
      statTokens.textContent = data.tokens_saved.toLocaleString();

      // Render Agents
      if (data.agents && data.agents.length > 0) {
        agentsContainer.innerHTML = data.agents.map(a => `
          <div class="agent-item">
            <div class="agent-item-title">
              <span>🛡️ ${a.agent_id}</span>
              <span class="badge badge-success">${a.version} • ${a.status}</span>
            </div>
            <div class="agent-meta">
              <span>Domaine : <strong>${a.target_domain}</strong></span>
              <span>Outils : ${a.allowed_tools.map(t => `<span class="tool-tag">${t}</span>`).join(" ")}</span>
            </div>
          </div>
        `).join("");
      } else {
        agentsContainer.innerHTML = `<div class="empty-state">Aucun sous-agent actif pour le moment.</div>`;
      }

      // Render Clusters
      if (data.clusters && data.clusters.length > 0) {
        clustersContainer.innerHTML = data.clusters.map(c => `
          <div class="cluster-item">
            <div class="agent-item-title">
              <span>🧬 ${c.domain_tag}</span>
              <span class="badge ${c.eligible ? 'badge-warning' : 'badge-info'}">
                ${c.eligible ? 'ÉLIGIBLE SPÉCIALISATION' : 'EN OBSERVATION'}
              </span>
            </div>
            <div class="agent-meta">
              <span>Occurrences : ${c.occurrences}</span>
              <span>Score : ${c.composite_score}</span>
              <span>Erreurs : ${(c.error_rate * 100).toFixed(0)}%</span>
            </div>
          </div>
        `).join("");
      } else {
        clustersContainer.innerHTML = `<div class="empty-state">Aucun cluster détecté dans la télémétrie.</div>`;
      }
    } catch (err) {
      console.error("Erreur de chargement:", err);
    }
  }

  // Chips click helper
  document.querySelectorAll(".chip").forEach(btn => {
    btn.addEventListener("click", () => {
      promptInput.value = btn.getAttribute("data-text");
    });
  });

  // Routing test form submission
  routingForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const prompt = promptInput.value.trim();
    if (!prompt) return;

    const startTime = performance.now();
    try {
      const res = await fetch("/api/route", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt })
      });
      const data = await res.json();
      const elapsed = (performance.now() - startTime).toFixed(1);

      resultBox.style.display = "block";
      resultLatency.textContent = `${elapsed} ms`;
      resultJson.textContent = JSON.stringify(data, null, 2);

      if (data.source === "SEMANTIC_CACHE") {
        resultBadge.className = "badge badge-success";
        resultBadge.textContent = "⚡ CACHE SÉMANTIQUE (0 TOKENS)";
      } else if (data.source === "SPECIALIZED_SUBAGENT") {
        resultBadge.className = "badge badge-info";
        resultBadge.textContent = `🤖 SOUS-AGENT : ${data.agent_id}`;
      } else {
        resultBadge.className = "badge badge-warning";
        resultBadge.textContent = "🌐 ORCHESTRATEUR GÉNÉRALISTE";
      }

      // Refresh counters (e.g. cache hits)
      loadOverview();
    } catch (err) {
      console.error(err);
    }
  });

  // Trigger factory cycle button
  btnTrigger.addEventListener("click", async () => {
    btnTrigger.disabled = true;
    btnTrigger.innerHTML = `<span class="btn-icon">⏳</span> Exécution...`;
    try {
      const res = await fetch("/api/trigger-cycle", { method: "POST" });
      const result = await res.json();
      alert(`Cycle terminé !\nStatut: ${result.status}\nSous-agent: ${result.synthesized?.agent_id || 'N/A'}`);
      loadOverview();
    } catch (err) {
      alert("Erreur lors de l'exécution du cycle");
    } finally {
      btnTrigger.disabled = false;
      btnTrigger.innerHTML = `<span class="btn-icon">⚡</span> Déclencher Cycle Usine`;
    }
  });

  btnRefresh.addEventListener("click", loadOverview);

  // Initial load
  loadOverview();
});
