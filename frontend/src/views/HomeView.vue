<template>
  <div class="landing pi-backdrop">
    <!-- Sticky Header (shares exact brand mark & tokens with AppNav) -->
    <header class="pub-header">
      <nav class="pub-nav">
        <button class="brand-btn" @click="router.push('/')" aria-label="Pricing AI home">
          <div class="brand-mark">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
              <path d="M2.5 11.5L6 8L8.8 10.5L13.5 4.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
              <circle cx="13.5" cy="4.5" r="1.5" fill="currentColor"/>
            </svg>
          </div>
          <span class="brand-title">Pricing AI</span>
        </button>

        <div class="pub-links">
          <a href="#product">Product</a>
          <a href="#capabilities">Capabilities</a>
          <a href="#workflow">How it works</a>
        </div>

        <div class="pub-actions">
          <button class="btn-text" @click="router.push({ name: 'login' })">Sign in</button>
          <button class="btn-solid" @click="router.push({ name: 'login' })">
            Open Workspace <n-icon><ArrowForwardOutline /></n-icon>
          </button>
        </div>
      </nav>
    </header>

    <main class="pub-container">
      <!-- Editorial Hero -->
      <section class="hero">
        <div class="eyebrow-pill">
          <span class="eyebrow-dot"></span>
          Pricing, Inventory &amp; Demand Intelligence for Commerce Teams
        </div>
        <h1>Set every price with clarity, not guesswork.</h1>
        <p class="hero-lead">
          Turn historical orders into safe price recommendations, early stockout alerts,
          live price experiments, and plain-English answers—all inside one calm workspace.
        </p>
        <div class="hero-ctas">
          <button class="btn-solid btn-lg" @click="router.push({ name: 'login' })">
            Open your workspace <n-icon><ArrowForwardOutline /></n-icon>
          </button>
          <button class="btn-subtle btn-lg" @click="router.push({ name: 'register' })">
            Create an account
          </button>
        </div>
      </section>

      <!-- High-Craft Interactive-Style App Frame (Exact Mirror of AppShell) -->
      <section id="product" class="app-frame" aria-label="Workspace preview">
        <aside class="frame-rail">
          <div class="frame-brand">
            <div class="brand-mark sm">
              <svg width="13" height="13" viewBox="0 0 16 16" fill="none">
                <path d="M2.5 11.5L6 8L8.8 10.5L13.5 4.5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </div>
            <span>Pricing AI</span>
          </div>
          <div class="frame-group">
            <span class="fg-lbl">Workspace</span>
            <div class="fg-item">Overview</div>
            <div class="fg-item active">Price Insights</div>
          </div>
          <div class="frame-group">
            <span class="fg-lbl">Operations</span>
            <div class="fg-item">Catalog</div>
            <div class="fg-item">Sales &amp; Orders</div>
            <div class="fg-item">Inventory</div>
          </div>
          <div class="frame-group">
            <span class="fg-lbl">Growth</span>
            <div class="fg-item">Price Experiments</div>
            <div class="fg-item">Reports</div>
          </div>
        </aside>

        <div class="frame-stage">
          <div class="frame-topbar">
            <span class="frame-crumb">Workspace / <strong>Price Insights</strong></span>
            <span class="frame-chip">Goal: Maximize Revenue</span>
          </div>

          <div class="frame-body">
            <!-- Hairline KPI Strip -->
            <div class="frame-kpis">
              <div class="fk-cell">
                <span>Recommended Price</span>
                <strong class="pi-mono">$34.50</strong>
                <em class="pos">+14.2% revenue lift</em>
              </div>
              <div class="fk-cell">
                <span>Safe Price Limits</span>
                <strong class="pi-mono">$28 – $42</strong>
                <em>Within your floor &amp; ceiling</em>
              </div>
              <div class="fk-cell">
                <span>Price Experiment</span>
                <strong>Option B</strong>
                <em class="pos">Clear winner · 98% conf.</em>
              </div>
              <div class="fk-cell">
                <span>Inventory Watch</span>
                <strong class="pi-mono">2 Items Low</strong>
                <em class="warn">Restock suggested</em>
              </div>
            </div>

            <div class="frame-split">
              <div class="frame-card">
                <div class="fc-head">
                  <div>
                    <strong>Revenue by Price Point</strong>
                    <span>Espresso Beans (1kg)</span>
                  </div>
                  <span class="fc-pill pi-mono">Peak at $34.50</span>
                </div>
                <svg viewBox="0 0 400 132" class="fc-svg" aria-hidden="true">
                  <defs>
                    <linearGradient id="heroCurveGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stop-color="#0d6e52" stop-opacity="0.18" />
                      <stop offset="100%" stop-color="#0d6e52" stop-opacity="0.0" />
                    </linearGradient>
                  </defs>
                  <line x1="12" y1="32" x2="388" y2="32" stroke="rgba(12,17,15,0.05)" />
                  <line x1="12" y1="72" x2="388" y2="72" stroke="rgba(12,17,15,0.05)" />
                  <line x1="12" y1="112" x2="388" y2="112" stroke="rgba(12,17,15,0.06)" />
                  <path
                    d="M 12 104 C 82 88, 148 26, 218 20 C 282 16, 336 62, 388 92 L 388 118 L 12 118 Z"
                    fill="url(#heroCurveGrad)"
                  />
                  <path
                    d="M 12 104 C 82 88, 148 26, 218 20 C 282 16, 336 62, 388 92"
                    fill="none"
                    stroke="#0d6e52"
                    stroke-width="2.2"
                    stroke-linecap="round"
                  />
                  <line x1="218" y1="20" x2="218" y2="118" stroke="#0d6e52" stroke-dasharray="3 3" stroke-opacity="0.45" />
                  <circle cx="218" cy="20" r="4.5" fill="#0d6e52" stroke="#ffffff" stroke-width="2" />
                </svg>
                <div class="fc-axis pi-mono">
                  <span>$28</span><span>$31</span><span class="active">$34.50</span><span>$38</span><span>$42</span>
                </div>
              </div>

              <div class="frame-card">
                <div class="fc-head">
                  <div>
                    <strong>AI Business Advisor</strong>
                    <span>Grounded in your live numbers</span>
                  </div>
                </div>
                <div class="fc-chat">
                  <div class="fc-msg user">Why did revenue jump last month?</div>
                  <div class="fc-msg bot">
                    Revenue grew <strong>+14.2%</strong> (+$6,080), driven by higher unit volume on
                    <strong>Espresso Beans</strong> and your Option B price rollout.
                  </div>
                  <div class="fc-approve">
                    <span>Apply $34.50 to Espresso Beans?</span>
                    <span class="fc-approve-btn">Approve</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Hairline Bento Grid -->
      <section id="capabilities" class="bento-section">
        <div class="section-intro">
          <span class="kicker">Capabilities</span>
          <h2>Every decision connected: price, stock, and proof.</h2>
        </div>

        <div class="bento-grid">
          <article v-for="feature in features" :key="feature.title" class="bento-cell">
            <div class="bento-icon">
              <n-icon><component :is="feature.icon" /></n-icon>
            </div>
            <h3>{{ feature.title }}</h3>
            <p>{{ feature.description }}</p>
          </article>
        </div>
      </section>

      <!-- Editorial 3-Step Strip -->
      <section id="workflow" class="steps-panel pi-surface">
        <div class="steps-intro">
          <span class="kicker">How it works</span>
          <h2>From order history to an approved price in minutes.</h2>
          <p>
            Invite warehouse or store staff with dedicated logins—they handle restocking and order entry while unit costs and profit margins stay private to owners.
          </p>
        </div>

        <ol class="steps-list">
          <li v-for="(step, idx) in steps" :key="step.title">
            <span class="step-idx pi-mono">0{{ idx + 1 }}</span>
            <div>
              <strong>{{ step.title }}</strong>
              <p>{{ step.detail }}</p>
            </div>
          </li>
        </ol>
      </section>
    </main>

    <footer class="pub-footer">
      <div class="pub-footer-inner">
        <div class="footer-brand">
          <div class="brand-mark sm">
            <svg width="13" height="13" viewBox="0 0 16 16" fill="none">
              <path d="M2.5 11.5L6 8L8.8 10.5L13.5 4.5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <span>Pricing AI</span>
        </div>
        <span class="footer-copy">Smart Pricing, Inventory &amp; Demand Platform</span>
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

const features = [
  {
    icon: AnalyticsOutline,
    title: 'Smart Demand Forecasting',
    description: 'Understands how price changes, seasons, and holidays affect unit sales across every SKU.',
  },
  {
    icon: LayersOutline,
    title: 'Stock-Aware Pricing',
    description: 'Monitors days of stock remaining, flags items before they run out, and protects margin when stock is tight.',
  },
  {
    icon: FlaskOutline,
    title: 'Live Price Experiments',
    description: 'Compare Option A against Option B on real orders and see when a clear winner emerges.',
  },
  {
    icon: ChatbubblesOutline,
    title: 'AI Business Advisor',
    description: 'Ask plain-English questions about sales drivers or stock risks—and approve suggested actions in one click.',
  },
  {
    icon: DocumentTextOutline,
    title: 'Automated Briefings & PDFs',
    description: 'Schedule daily, weekly, or monthly executive summaries delivered straight to your inbox with PDF exports.',
  },
  {
    icon: ShieldCheckmarkOutline,
    title: 'Owner & Staff Permissions',
    description: 'Share operational access with staff while keeping unit costs, profit figures, and price changes owner-only.',
  },
]

const steps = [
  {
    title: 'Import your catalog & orders',
    detail: 'Upload a CSV or log sales directly alongside your minimum and maximum price limits.',
  },
  {
    title: 'Review price & stock recommendations',
    detail: 'Inspect projected revenue curves, days of stock remaining, and suggested restock quantities.',
  },
  {
    title: 'Approve prices & track real lift',
    detail: 'Roll out new prices with one click or validate them first with a side-by-side price experiment.',
  },
]
</script>

<style scoped>
.landing {
  min-height: 100vh;
  color: var(--ink);
}

.pub-header {
  position: sticky;
  top: 0;
  z-index: 50;
  background: rgba(250, 250, 249, 0.86);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--hairline);
}

.pub-nav {
  max-width: 1200px;
  margin: 0 auto;
  height: 60px;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.brand-btn {
  border: 0;
  background: transparent;
  padding: 0;
  display: inline-flex;
  align-items: center;
  gap: 9px;
  cursor: pointer;
}

.brand-mark {
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: var(--brand);
  color: #ffffff;
  display: grid;
  place-items: center;
}

.brand-mark.sm {
  width: 22px;
  height: 22px;
  border-radius: 6px;
}

.brand-title {
  font-family: var(--font-display);
  font-size: 14.5px;
  font-weight: 700;
  color: var(--ink);
  letter-spacing: -0.02em;
}

.pub-links {
  display: flex;
  gap: 26px;
}

.pub-links a {
  font-size: 13px;
  font-weight: 500;
  color: var(--ink-2);
  transition: color 0.14s;
}

.pub-links a:hover {
  color: var(--ink);
}

.pub-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn-text {
  border: 0;
  background: transparent;
  color: var(--ink-2);
  font-size: 13px;
  font-weight: 550;
  padding: 7px 12px;
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.btn-text:hover {
  background: var(--bg-subtle);
  color: var(--ink);
}

.btn-solid {
  border: 0;
  background: var(--brand);
  color: #ffffff;
  font-size: 13px;
  font-weight: 600;
  padding: 8px 14px;
  border-radius: var(--radius-sm);
  display: inline-flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  box-shadow: 0 1px 2px rgba(13, 110, 82, 0.2);
  transition: background 0.14s, transform 0.14s;
}

.btn-solid:hover {
  background: var(--brand-hover);
}

.btn-subtle {
  border: 1px solid var(--hairline-strong);
  background: var(--surface);
  color: var(--ink);
  font-size: 13px;
  font-weight: 600;
  padding: 8px 14px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: border-color 0.14s, background 0.14s;
}

.btn-subtle:hover {
  background: var(--bg-subtle);
}

.btn-lg {
  height: 42px;
  padding: 0 18px;
  font-size: 13.5px;
}

.pub-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px 88px;
}

.hero {
  max-width: 760px;
  margin: 0 auto;
  padding: 72px 0 48px;
  text-align: center;
}

.eyebrow-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 5px 12px;
  border-radius: 999px;
  background: var(--surface);
  border: 1px solid var(--hairline);
  box-shadow: var(--shadow-xs);
  font-size: 12px;
  font-weight: 550;
  color: var(--ink-2);
  margin-bottom: 22px;
}

.eyebrow-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand);
}

.hero h1 {
  font-size: clamp(36px, 5.2vw, 56px);
  font-weight: 800;
  line-height: 1.06;
  letter-spacing: -0.04em;
}

.hero-lead {
  max-width: 590px;
  margin: 18px auto 0;
  font-size: 16px;
  line-height: 1.65;
  color: var(--ink-2);
}

.hero-ctas {
  margin-top: 28px;
  display: flex;
  justify-content: center;
  gap: 10px;
  flex-wrap: wrap;
}

/* App Frame Preview */
.app-frame {
  background: var(--surface);
  border: 1px solid var(--hairline-strong);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  display: grid;
  grid-template-columns: 196px 1fr;
  overflow: hidden;
  margin-bottom: 88px;
}

.frame-rail {
  background: var(--bg-subtle);
  border-right: 1px solid var(--hairline);
  padding: 14px 10px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.frame-brand {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 2px 6px 10px;
  border-bottom: 1px solid var(--hairline);
  font-family: var(--font-display);
  font-size: 12.5px;
  font-weight: 700;
}

.frame-group {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.fg-lbl {
  font-size: 10px;
  font-weight: 600;
  color: var(--ink-4);
  padding: 0 8px 4px;
}

.fg-item {
  font-size: 12px;
  color: var(--ink-2);
  padding: 6px 8px;
  border-radius: 6px;
}

.fg-item.active {
  background: var(--surface);
  color: var(--ink);
  font-weight: 600;
  box-shadow: 0 1px 2px rgba(12, 17, 15, 0.05), 0 0 0 1px var(--hairline);
}

.frame-stage {
  background: var(--bg-canvas);
  display: flex;
  flex-direction: column;
}

.frame-topbar {
  height: 44px;
  padding: 0 20px;
  border-bottom: 1px solid var(--hairline);
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 12px;
  color: var(--ink-3);
}

.frame-topbar strong {
  color: var(--ink);
}

.frame-chip {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 6px;
  background: var(--brand-soft);
  color: var(--brand);
}

.frame-body {
  padding: 18px 20px 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.frame-kpis {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  background: var(--surface);
  border: 1px solid var(--hairline);
  border-radius: 10px;
  overflow: hidden;
}

.fk-cell {
  padding: 13px 15px;
  border-right: 1px solid var(--hairline);
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.fk-cell:last-child {
  border-right: 0;
}

.fk-cell span {
  font-size: 11px;
  color: var(--ink-3);
  font-weight: 550;
}

.fk-cell strong {
  font-family: var(--font-display);
  font-size: 19px;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.fk-cell em {
  font-style: normal;
  font-size: 11px;
  color: var(--ink-3);
}

.fk-cell em.pos { color: var(--pos); font-weight: 550; }
.fk-cell em.warn { color: var(--warn); font-weight: 550; }

.frame-split {
  display: grid;
  grid-template-columns: 1.12fr 0.88fr;
  gap: 14px;
}

.frame-card {
  background: var(--surface);
  border: 1px solid var(--hairline);
  border-radius: 10px;
  padding: 15px 16px;
}

.fc-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 10px;
}

.fc-head strong {
  display: block;
  font-size: 13px;
}

.fc-head span {
  font-size: 11.5px;
  color: var(--ink-3);
}

.fc-pill {
  font-size: 10.5px;
  font-weight: 600;
  padding: 2px 7px;
  border-radius: 5px;
  background: var(--brand-soft);
  color: var(--brand) !important;
}

.fc-svg {
  width: 100%;
  height: 116px;
  display: block;
}

.fc-axis {
  display: flex;
  justify-content: space-between;
  font-size: 10.5px;
  color: var(--ink-4);
  margin-top: 4px;
}

.fc-axis .active {
  color: var(--brand);
  font-weight: 700;
}

.fc-chat {
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 12px;
}

.fc-msg {
  padding: 8px 11px;
  border-radius: 8px;
  line-height: 1.45;
}

.fc-msg.user {
  align-self: flex-end;
  background: var(--ink);
  color: #ffffff;
}

.fc-msg.bot {
  background: var(--bg-canvas);
  border: 1px solid var(--hairline);
  color: var(--ink);
}

.fc-approve {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 7px 10px;
  border-radius: 7px;
  background: var(--brand-soft);
  border: 1px solid var(--brand-border);
  font-size: 11.5px;
  font-weight: 600;
}

.fc-approve-btn {
  padding: 3px 9px;
  border-radius: 5px;
  background: var(--brand);
  color: #ffffff;
  font-size: 11px;
}

/* Hairline Bento Grid */
.bento-section {
  margin-bottom: 72px;
}

.section-intro {
  max-width: 560px;
  margin-bottom: 26px;
}

.kicker {
  display: block;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--brand);
  margin-bottom: 6px;
}

.section-intro h2,
.steps-intro h2 {
  font-size: 28px;
  font-weight: 750;
  line-height: 1.16;
  letter-spacing: -0.03em;
}

.bento-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  background: var(--surface);
  border: 1px solid var(--hairline);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-xs);
}

.bento-cell {
  padding: 26px;
  border-right: 1px solid var(--hairline);
  border-bottom: 1px solid var(--hairline);
}

.bento-cell:nth-child(3n) {
  border-right: 0;
}

.bento-cell:nth-last-child(-n + 3) {
  border-bottom: 0;
}

.bento-icon {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  background: var(--bg-subtle);
  color: var(--brand);
  display: grid;
  place-items: center;
  font-size: 17px;
  margin-bottom: 14px;
}

.bento-cell h3 {
  font-size: 15px;
  font-weight: 700;
  margin-bottom: 6px;
}

.bento-cell p {
  font-size: 13px;
  line-height: 1.55;
  color: var(--ink-2);
}

/* Steps Panel */
.steps-panel {
  padding: 36px;
  border-radius: var(--radius-lg);
  display: grid;
  grid-template-columns: 0.9fr 1.1fr;
  gap: 48px;
}

.steps-intro p {
  margin-top: 12px;
  font-size: 13.5px;
  line-height: 1.6;
  color: var(--ink-2);
}

.steps-list {
  list-style: none;
  display: flex;
  flex-direction: column;
}

.steps-list li {
  display: flex;
  gap: 16px;
  padding: 15px 0;
  border-bottom: 1px solid var(--hairline);
}

.steps-list li:first-child { padding-top: 0; }
.steps-list li:last-child { border-bottom: 0; padding-bottom: 0; }

.step-idx {
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: var(--bg-subtle);
  color: var(--ink);
  font-size: 11.5px;
  font-weight: 600;
  display: grid;
  place-items: center;
  flex-shrink: 0;
}

.steps-list strong {
  display: block;
  font-size: 14px;
  margin-bottom: 2px;
}

.steps-list p {
  font-size: 13px;
  color: var(--ink-2);
}

.pub-footer {
  border-top: 1px solid var(--hairline);
  background: var(--surface);
}

.pub-footer-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 18px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.footer-brand {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-family: var(--font-display);
  font-size: 13px;
  font-weight: 700;
}

.footer-copy {
  font-size: 12px;
  color: var(--ink-3);
}

@media (max-width: 960px) {
  .app-frame { grid-template-columns: 1fr; }
  .frame-rail, .pub-links { display: none; }
  .frame-kpis { grid-template-columns: 1fr 1fr; }
  .frame-split, .bento-grid, .steps-panel { grid-template-columns: 1fr; }
  .bento-cell { border-right: 0 !important; border-bottom: 1px solid var(--hairline) !important; }
  .bento-cell:last-child { border-bottom: 0 !important; }
}
</style>
