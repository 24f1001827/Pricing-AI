<template>
  <div class="home pi-grid-bg">
    <!-- Unified Top Nav (matches AppNav style) -->
    <header class="home-nav-wrap">
      <nav class="home-nav">
        <button class="brand" @click="router.push('/')" aria-label="Pricing Intelligence home">
          <div class="brand-icon">PI</div>
          <span class="brand-name">Pricing Intelligence</span>
        </button>

        <div class="nav-links-public">
          <a href="#capabilities" class="pub-link">Capabilities</a>
          <a href="#workflow" class="pub-link">How it works</a>
        </div>

        <div class="nav-actions">
          <button class="btn-ghost" @click="router.push({ name: 'login' })">Sign in</button>
          <button class="btn-primary" @click="router.push({ name: 'login' })">
            Open workspace <n-icon><ArrowForwardOutline /></n-icon>
          </button>
        </div>
      </nav>
    </header>

    <main class="container">
      <!-- Hero -->
      <section class="hero">
        <div class="hero-pill">
          <span class="pill-dot"></span>
          Demand Forecasting · Price Optimization · Inventory AI
        </div>
        <h1>Turn sales signals into pricing confidence.</h1>
        <p class="hero-copy">
          Pricing Intelligence brings chronological AutoML forecasting, guardrail-safe price optimization,
          A/B price testing, and conversational BI into one unified workspace.
        </p>
        <div class="hero-actions">
          <button class="btn-primary btn-lg" @click="router.push({ name: 'login' })">
            Open your workspace <n-icon><ArrowForwardOutline /></n-icon>
          </button>
          <button class="btn-outline btn-lg" @click="router.push({ name: 'register' })">
            Create an account
          </button>
        </div>
      </section>

      <!-- Live Workspace Preview (mirrors post-login Dashboard & Predictions cards) -->
      <section class="preview-shell" aria-label="Workspace preview">
        <div class="preview-topbar">
          <div class="preview-dots"><span></span><span></span><span></span></div>
          <span class="preview-url pi-mono">workspace / predictions &amp; inventory</span>
          <span class="preview-badge">LIVE MODEL</span>
        </div>

        <div class="preview-body">
          <div class="preview-kpis">
            <div class="p-stat">
              <p class="p-label">Projected Revenue</p>
              <p class="p-val pi-mono">$48,920</p>
              <p class="p-delta pos">+14.2% vs baseline</p>
            </div>
            <div class="p-stat">
              <p class="p-label">Optimal Price (SKU-104)</p>
              <p class="p-val pi-mono">$34.50</p>
              <p class="p-delta">Guardrails: $28 – $42</p>
            </div>
            <div class="p-stat">
              <p class="p-label">A/B Price Test</p>
              <p class="p-val pi-mono">Variant B</p>
              <p class="p-delta pos">p = 0.018 · Significant</p>
            </div>
            <div class="p-stat">
              <p class="p-label">Stockout Watch</p>
              <p class="p-val pi-mono">2 SKUs</p>
              <p class="p-delta warn">Reorder alerts active</p>
            </div>
          </div>

          <div class="preview-grid">
            <div class="p-panel">
              <div class="p-panel-head">
                <strong>Price-Demand Optimization</strong>
                <span class="p-tag">TimeSeriesSplit AutoML</span>
              </div>
              <div class="p-bars">
                <div v-for="bar in previewBars" :key="bar.price" class="p-bar-col">
                  <div class="p-bar-track">
                    <div
                      class="p-bar-fill"
                      :class="{ active: bar.active }"
                      :style="{ height: bar.height + '%' }"
                    ></div>
                  </div>
                  <span class="p-bar-lbl pi-mono">{{ bar.price }}</span>
                </div>
              </div>
            </div>

            <div class="p-panel">
              <div class="p-panel-head">
                <strong>AI Analytics Assistant</strong>
                <span class="p-tag">13 SQL + ML Tools</span>
              </div>
              <div class="p-chat">
                <div class="p-msg user">Why did revenue jump in February?</div>
                <div class="p-msg bot">
                  Revenue rose <strong>+14.2%</strong> (+$6,080), driven by higher volume on
                  <strong>Espresso Beans</strong> (+19%) and Variant B price lift.
                </div>
                <div class="p-proposal">
                  <span>Proposal: Apply $34.50 to Espresso Beans</span>
                  <span class="p-confirm-chip">Confirm</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Capabilities Bento -->
      <section id="capabilities" class="capabilities-section">
        <div class="section-head">
          <p class="section-kicker">Core capabilities</p>
          <h2>Everything needed to price, stock, and measure ROI.</h2>
        </div>

        <div class="capabilities-grid">
          <article v-for="feature in features" :key="feature.title" class="cap-card">
            <div class="cap-icon">
              <n-icon><component :is="feature.icon" /></n-icon>
            </div>
            <h3>{{ feature.title }}</h3>
            <p>{{ feature.description }}</p>
          </article>
        </div>
      </section>

      <!-- Workflow -->
      <section id="workflow" class="workflow-card">
        <div class="workflow-left">
          <p class="section-kicker">One connected workflow</p>
          <h2>From raw order history to an approved price.</h2>
          <p class="workflow-sub">
            Built for owners and teams: role-based access keeps sensitive cost and margin data private while empowering operations staff.
          </p>
        </div>
        <ol class="workflow-steps">
          <li v-for="(step, index) in steps" :key="step.title">
            <span class="step-num pi-mono">0{{ index + 1 }}</span>
            <div>
              <strong>{{ step.title }}</strong>
              <p>{{ step.detail }}</p>
            </div>
          </li>
        </ol>
      </section>
    </main>

    <footer class="home-footer">
      <div class="footer-inner">
        <div class="brand-footer">
          <div class="brand-icon sm">PI</div>
          <span>Pricing Intelligence</span>
        </div>
        <span class="footer-note">Dynamic Pricing, Inventory &amp; Demand Intelligence</span>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { NIcon } from 'naive-ui'
import {
  AnalyticsOutline,
  ArrowForwardOutline,
  ChatbubblesOutline,
  DocumentTextOutline,
  FlaskOutline,
  LayersOutline,
  ShieldCheckmarkOutline,
} from '@vicons/ionicons5'

const router = useRouter()

const previewBars = [
  { price: '$26', height: 52, active: false },
  { price: '$29', height: 68, active: false },
  { price: '$32', height: 84, active: false },
  { price: '$34.5', height: 96, active: true },
  { price: '$37', height: 81, active: false },
  { price: '$40', height: 61, active: false },
]

const features = [
  {
    icon: AnalyticsOutline,
    title: 'Chronological AutoML',
    description: 'Evaluates linear and tree-based models with time-series cross-validation and leakage protection.',
  },
  {
    icon: LayersOutline,
    title: 'Inventory-Aware Pricing',
    description: 'Computes safety stock, reorder points, and EOQ—raising prices when SKUs approach stockout risk.',
  },
  {
    icon: FlaskOutline,
    title: 'A/B Price Testing Tracker',
    description: 'Compare Variant A vs Variant B on live order revenue, profit, and statistical significance.',
  },
  {
    icon: ChatbubblesOutline,
    title: '13-Tool AI Assistant',
    description: 'Ask plain-English questions backed by SQL aggregations, inline charts, and UI-confirmed proposals.',
  },
  {
    icon: DocumentTextOutline,
    title: 'Automated PDF & Email Reports',
    description: 'Schedule daily, weekly, or monthly executive briefings with CSS trend charts and PDF attachments.',
  },
  {
    icon: ShieldCheckmarkOutline,
    title: 'Role-Based Access Control',
    description: 'Workspace sharing for Owners and Employees with cost/profit redaction and scoped AI tools.',
  },
]

const steps = [
  {
    title: 'Upload products & order history',
    detail: 'Import CSVs or record orders directly with min/max price guardrails and lead times.',
  },
  {
    title: 'Train & evaluate automatically',
    detail: 'Background workers select the winning model and track nightly predicted-vs-actual accuracy.',
  },
  {
    title: 'Approve prices & run experiments',
    detail: 'Apply recommendations with one click, monitor stock alerts, and verify lift with A/B tests.',
  },
]
</script>

<style scoped>
.home {
  min-height: 100vh;
  color: var(--text-primary);
}

.home-nav-wrap {
  position: sticky;
  top: 0;
  z-index: 50;
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: blur(14px);
  border-bottom: 1px solid var(--border);
}

.home-nav {
  max-width: 1200px;
  margin: 0 auto;
  height: 68px;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.brand {
  border: 0;
  background: transparent;
  padding: 0;
  display: inline-flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.brand-icon {
  width: 34px;
  height: 34px;
  background: var(--primary);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.04em;
  color: #ffffff;
}

.brand-icon.sm {
  width: 26px;
  height: 26px;
  border-radius: 7px;
  font-size: 9px;
}

.brand-name {
  font-size: 15px;
  font-weight: 750;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}

.nav-links-public {
  display: flex;
  gap: 24px;
}

.pub-link {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  transition: color 0.15s;
}

.pub-link:hover {
  color: var(--primary);
}

.nav-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.btn-ghost {
  border: 0;
  background: transparent;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 650;
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.btn-ghost:hover {
  background: var(--surface-2);
  color: var(--text-primary);
}

.btn-primary {
  border: 0;
  background: var(--primary);
  color: #ffffff;
  font-size: 13px;
  font-weight: 650;
  padding: 9px 16px;
  border-radius: var(--radius-sm);
  display: inline-flex;
  align-items: center;
  gap: 7px;
  cursor: pointer;
  box-shadow: var(--shadow-xs);
  transition: background 0.15s, transform 0.15s;
}

.btn-primary:hover {
  background: var(--primary-dark);
  transform: translateY(-1px);
}

.btn-outline {
  border: 1px solid var(--border-strong);
  background: var(--surface);
  color: var(--text-primary);
  font-size: 13px;
  font-weight: 650;
  padding: 9px 16px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: border-color 0.15s, background 0.15s;
}

.btn-outline:hover {
  border-color: var(--primary);
  background: var(--primary-light);
}

.btn-lg {
  font-size: 14px;
  padding: 12px 20px;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px 80px;
}

.hero {
  max-width: 820px;
  margin: 0 auto;
  padding: 72px 0 48px;
  text-align: center;
}

.hero-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  border-radius: 999px;
  background: var(--surface);
  border: 1px solid var(--border);
  box-shadow: var(--shadow-xs);
  font-size: 12px;
  font-weight: 650;
  color: var(--primary);
  margin-bottom: 22px;
}

.pill-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--primary);
}

.hero h1 {
  font-size: clamp(36px, 5.2vw, 60px);
  font-weight: 800;
  line-height: 1.06;
  letter-spacing: -0.04em;
  color: var(--text-primary);
}

.hero-copy {
  max-width: 620px;
  margin: 20px auto 0;
  font-size: 17px;
  line-height: 1.65;
  color: var(--text-secondary);
}

.hero-actions {
  margin-top: 30px;
  display: flex;
  justify-content: center;
  gap: 12px;
  flex-wrap: wrap;
}

/* Preview Shell */
.preview-shell {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  overflow: hidden;
  margin-bottom: 84px;
}

.preview-topbar {
  height: 42px;
  padding: 0 18px;
  background: var(--surface-2);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.preview-dots {
  display: flex;
  gap: 6px;
}

.preview-dots span {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: var(--border-strong);
}

.preview-url {
  font-size: 11px;
  color: var(--text-muted);
}

.preview-badge {
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0.06em;
  padding: 3px 8px;
  border-radius: 6px;
  background: var(--primary-light);
  color: var(--primary);
}

.preview-body {
  padding: 22px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.preview-kpis {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.p-stat {
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 14px 16px;
}

.p-label {
  font-size: 11px;
  font-weight: 650;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-muted);
  margin-bottom: 6px;
}

.p-val {
  font-size: 22px;
  font-weight: 750;
  color: var(--text-primary);
}

.p-delta {
  font-size: 11px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-top: 4px;
}

.p-delta.pos { color: var(--primary); }
.p-delta.warn { color: var(--warning); }

.preview-grid {
  display: grid;
  grid-template-columns: 1.1fr 0.9fr;
  gap: 16px;
}

.p-panel {
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 16px 18px;
  background: var(--surface);
}

.p-panel-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
  font-size: 13px;
}

.p-tag {
  font-size: 11px;
  font-weight: 650;
  padding: 3px 8px;
  border-radius: 6px;
  background: var(--surface-2);
  color: var(--text-secondary);
}

.p-bars {
  height: 132px;
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 12px;
  align-items: end;
}

.p-bar-col {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.p-bar-track {
  flex: 1;
  width: 100%;
  background: var(--surface-2);
  border-radius: 7px;
  display: flex;
  align-items: flex-end;
  overflow: hidden;
}

.p-bar-fill {
  width: 100%;
  background: #b9ddd0;
  border-radius: 7px;
}

.p-bar-fill.active {
  background: var(--primary);
}

.p-bar-lbl {
  font-size: 11px;
  color: var(--text-muted);
}

.p-chat {
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 12px;
}

.p-msg {
  padding: 9px 12px;
  border-radius: 10px;
  line-height: 1.45;
}

.p-msg.user {
  align-self: flex-end;
  background: var(--primary);
  color: #ffffff;
  font-weight: 500;
}

.p-msg.bot {
  background: var(--surface-2);
  color: var(--text-primary);
}

.p-proposal {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  border-radius: 9px;
  border: 1px solid #c5e3d6;
  background: var(--primary-light);
  font-size: 11px;
  font-weight: 650;
  color: var(--primary-dark);
}

.p-confirm-chip {
  padding: 3px 9px;
  border-radius: 6px;
  background: var(--primary);
  color: #ffffff;
}

/* Capabilities */
.capabilities-section {
  margin-bottom: 72px;
}

.section-head {
  max-width: 600px;
  margin-bottom: 28px;
}

.section-kicker {
  font-size: 11px;
  font-weight: 750;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--primary);
  margin-bottom: 6px;
}

.section-head h2,
.workflow-left h2 {
  font-size: 28px;
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 1.18;
}

.capabilities-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.cap-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 24px;
  box-shadow: var(--shadow-xs);
}

.cap-card:hover {
  border-color: var(--border-strong);
  box-shadow: var(--shadow-sm);
}

.cap-icon {
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: var(--primary-light);
  color: var(--primary);
  display: grid;
  place-items: center;
  font-size: 19px;
  margin-bottom: 16px;
}

.cap-card h3 {
  font-size: 16px;
  font-weight: 700;
  margin-bottom: 8px;
}

.cap-card p {
  font-size: 13.5px;
  line-height: 1.55;
  color: var(--text-secondary);
}

/* Workflow */
.workflow-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 36px;
  display: grid;
  grid-template-columns: 0.9fr 1.1fr;
  gap: 48px;
  box-shadow: var(--shadow-sm);
}

.workflow-sub {
  margin-top: 12px;
  font-size: 14px;
  line-height: 1.6;
  color: var(--text-secondary);
}

.workflow-steps {
  list-style: none;
  display: flex;
  flex-direction: column;
}

.workflow-steps li {
  display: flex;
  gap: 18px;
  padding: 16px 0;
  border-bottom: 1px solid var(--border);
}

.workflow-steps li:first-child {
  padding-top: 0;
}

.workflow-steps li:last-child {
  border-bottom: 0;
  padding-bottom: 0;
}

.step-num {
  font-size: 12px;
  font-weight: 700;
  color: var(--primary);
  background: var(--primary-light);
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
}

.workflow-steps strong {
  display: block;
  font-size: 14px;
  margin-bottom: 3px;
}

.workflow-steps p {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.45;
}

.home-footer {
  border-top: 1px solid var(--border);
  background: var(--surface);
}

.footer-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.brand-footer {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 700;
}

.footer-note {
  font-size: 12px;
  color: var(--text-muted);
}

@media (max-width: 900px) {
  .preview-kpis { grid-template-columns: repeat(2, 1fr); }
  .preview-grid, .capabilities-grid, .workflow-card { grid-template-columns: 1fr; }
  .nav-links-public { display: none; }
}

@media (max-width: 560px) {
  .hero { padding: 48px 0 32px; }
  .preview-kpis { grid-template-columns: 1fr; }
  .workflow-card { padding: 24px; gap: 24px; }
}
</style>
