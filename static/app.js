const statusEl = document.querySelector("#status");
const runtimeEl = document.querySelector("#runtime");
const metricsEl = document.querySelector("#metrics");
const examplesEl = document.querySelector("#examples");
const questionEl = document.querySelector("#question");
const temperatureEl = document.querySelector("#temperature");
const tempValueEl = document.querySelector("#tempValue");
const maxTokensEl = document.querySelector("#maxTokens");
const submitEl = document.querySelector("#submit");
const reasoningEl = document.querySelector("#reasoning");
const answerEl = document.querySelector("#answer");
const noteEl = document.querySelector("#note");
const formatEl = document.querySelector("#format");

function percent(value) {
  if (value === undefined || value === null) return "--";
  return `${(Number(value) * 100).toFixed(2)}%`;
}

function renderMetrics(metrics) {
  const names = Object.keys(metrics || {});
  if (!names.length) {
    metricsEl.innerHTML = '<p class="runtime">未找到 metrics 文件。</p>';
    return;
  }
  metricsEl.innerHTML = names.map((name) => {
    const item = metrics[name] || {};
    return `
      <div class="metric-card">
        <strong>${name.toUpperCase()}</strong>
        <div class="metric-row"><span>solve rate</span><b>${percent(item.solve_rate?.mean)}</b></div>
        <div class="metric-row"><span>format rate</span><b>${percent(item.format_rate?.mean)}</b></div>
        <div class="metric-row"><span>thinking tokens</span><b>${item.avg_thinking_tokens?.mean ?? "--"}</b></div>
      </div>
    `;
  }).join("");
}

function renderExamples(examples) {
  examplesEl.innerHTML = (examples || []).map((item) => `
    <button class="example" type="button" data-question="${encodeURIComponent(item.question)}">
      ${item.question}
    </button>
  `).join("");
  examplesEl.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => {
      questionEl.value = decodeURIComponent(button.dataset.question);
      questionEl.focus();
    });
  });
}

async function loadStatus() {
  const response = await fetch("/api/status");
  const data = await response.json();
  statusEl.textContent = data.ready ? "模型就绪" : "需要配置";
  statusEl.className = `status ${data.ready ? "ready" : "error"}`;
  runtimeEl.textContent = `${data.message}。模型：${data.model_path}；LoRA：${data.lora_dir}`;
  renderMetrics(data.metrics);
  renderExamples(data.examples);
}

async function generate() {
  const question = questionEl.value.trim();
  if (!question) {
    questionEl.focus();
    return;
  }

  submitEl.disabled = true;
  submitEl.textContent = "生成中";
  reasoningEl.textContent = "模型加载和生成可能需要一会儿，首次运行尤其慢。";
  answerEl.textContent = "--";
  noteEl.textContent = "";
  formatEl.textContent = "生成中";

  try {
    const response = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        temperature: Number(temperatureEl.value),
        max_new_tokens: Number(maxTokensEl.value),
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "生成失败");
    }
    reasoningEl.textContent = data.reasoning || data.response || "没有解析到输出。";
    answerEl.textContent = data.answer || "--";
    formatEl.textContent = data.has_format ? "格式正确" : "未匹配标签";
    noteEl.textContent = `设备：${data.device}；耗时：${data.elapsed_seconds}s`;
  } catch (error) {
    reasoningEl.textContent = "请求失败。";
    answerEl.textContent = "--";
    formatEl.textContent = "失败";
    noteEl.textContent = error.message;
  } finally {
    submitEl.disabled = false;
    submitEl.textContent = "生成";
  }
}

temperatureEl.addEventListener("input", () => {
  tempValueEl.textContent = temperatureEl.value;
});
submitEl.addEventListener("click", generate);
questionEl.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
    generate();
  }
});

loadStatus();
