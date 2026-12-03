<template>
  <div class="home pi-grid-bg">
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
      <section class="hero">
        <div class="hero-pill">
          <span class="pill-dot"></span>
          Smart Pricing · Inventory Watch · AI Business Assistant
        </div>
        <h1>Price every product with clarity and confidence.</h1>
        <p class="hero-copy">
          Pricing Intelligence turns your sales history into clear price recommendations,
          stockout alerts, live price experiments, and plain-English answers—all in one workspace.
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

      <!-- Authentic Sidebar + Workspace Preview -->
      <section class="preview-shell" aria-label="Workspace preview">
        <aside class="preview-sidebar">
          <div class="ps-brand">
            <div class="brand-icon sm">PI</div>
            <span>Pricing Intelligence</span>
          </div>
          <div class="ps-nav">
            <div class="ps-item">Dashboard</div>
            <div class="ps-item">Products</div>
            <div class="ps-item">Orders</div>
            <div class="ps-item">Inventory</div>
            <div class="ps-item active">Price Insights</div>
            <div class="ps-item">A/B Tests</div>
            <div class="ps-item">Reports</div>
          </div>
        </aside>

        <div class="preview-main">
          <div class="preview-header">
            <div>
              <span class="p-kicker">Price Insights</span>
              <strong>Espresso Beans (1kg)</strong>
            </div>
            <span class="preview-badge">Recommended: $34.50</span>
          </div>

          <div class="preview-kpis">
            <div class="p-stat">
              <p class="p-label">Projected Revenue</p>
              <p class="p-val pi-mono">$48,920</p>
              <p class="p-delta pos">+14.2% vs current price</p>
            </div>
            <div class="p-stat">
              <p class="p-label">Safe Price Range</p>
              <p class="p-val pi-mono">$28 – $42</p>
              <p class="p-delta">Within your limits</p>
            </div>
            <div class="p-stat">
              <p class="p-label">Price Experiment</p>
              <p class="p-val">Option B</p>
              <p class="p-delta pos">Clear winner · 98% confidence</p>
            </div>
            <div class="p-stat">
              <p class="p-label">Stock Watch</p>
              <p class="p-val pi-mono">2 Items</p>
              <p class="p-delta warn">Reorder alerts active</p>
            </div>
          </div>

          <div class="preview-grid">
            <div class="p-panel">
              <div class="p-panel-head">
                <strong>Revenue by Price Point</strong>
                <span class="p-tag">Best at $34.50</span>
              </div>
              <svg viewBox="0 0 360 120" class="p-curve" aria-hidden="true">
                <defs>
                  <linearGradient id="curveFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stop-color="#146c53" stop-opacity="0.22" />
                    <stop offset="100%" stop-color="#146c53" stop-opacity="0.01" />
                  </linearGradient>
                </defs>
                <path
                  d="M 10 98 C 70 84, 130 28, 195 22 C 255 17, 305 62, 350 88 L 350 114 L 10 114 Z"
                  fill="url(#curveFill)"
                />
                <path
                  d="M 10 98 C 70 84, 130 28, 195 22 C 255 17, 305 62, 350 88"
                  fill="none"
                  stroke="#146c53"
                  stroke-width="2.5"
                  stroke-linecap="round"
                />
                <circle cx="195" cy="22" r="5" fill="#146c53" stroke="#ffffff" stroke-width="2" />
              </svg>
              <div class="p-curve-axis pi-mono">
                <span>$26</span><span>$30</span><span class="best">$34.50</span><span>$38</span><span>$42</span>
              </div>
            </div>

            <div class="p-panel">
              <div class="p-panel-head">
                <strong>AI Business Assistant</strong>
                <span class="p-tag">Instant Answers</span>
              </div>
              <div class="p-chat">
                <div class="p-msg user">Why did revenue jump in February?</div>
                <div class="p-msg bot">
                  Revenue grew <strong>+14.2%</strong> (+$6,080), led by higher unit sales on
                  <strong>Espresso Beans</strong> (+19%) and your Option B price test.
                </div>
                <div class="p-proposal">
                  <span>Apply $34.50 to Espresso Beans?</span>
                  <span class="p-confirm-chip">Approve</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section id="capabilities" class="capabilities-section">
        <div class="section-head">
          <p class="section-kicker">Built for business owners</p>
          <h2>Everything needed to price, stock, and grow margin.</h2>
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

      <section id="workflow" class="workflow-card">
        <div class="workflow-left">
          <p class="section-kicker">Simple workflow</p>
          <h2>From order history to an approved price in minutes.</h2>
          <p class="workflow-sub">
            Invite your warehouse or store staff with role-based permissions—they can restock and record orders while cost and profit numbers stay private.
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
        <span class="footer-note">Smart Pricing, Inventory &amp; Demand Platform</span>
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
    description: 'Learns how price, seasons, and promotions affect sales so you can plan ahead with confidence.',
  },
  {
    icon: LayersOutline,
    title: 'Stock-Aware Pricing',
    description: 'Tracks days of stock left, alerts you before items run out, and protects margin on low-stock products.',
  },
  {
    icon: FlaskOutline,
    title: 'A/B Price Testing',
    description: 'Test two prices on real orders and see which option earns more with clear confidence indicators.',
  },
  {
    icon: ChatbubblesOutline,
    title: 'AI Business Assistant',
    description: 'Ask plain-English questions about sales, trends, or stock—and approve suggested actions with one click.',
  },
  {
    icon: DocumentTextOutline,
    title: 'Automated PDF & Email Reports',
    description: 'Send daily, weekly, or monthly performance summaries straight to your inbox with PDF attachments.',
  },
  {
    icon: ShieldCheckmarkOutline,
    title: 'Team Access Controls',
    description: 'Add staff to manage inventory and orders while keeping unit costs, profit, and price changes owner-only.',
  },
]

const steps = [
  {
    title: 'Add products & order history',
    detail: 'Upload a CSV or log orders directly with your minimum and maximum price limits.',
  },
  {
    title: 'Generate price & stock insights',
    detail: 'The platform forecasts demand and flags items running low before they stock out.',
  },
  {
    title: 'Approve prices & track results',
    detail: 'Apply recommended prices with one click and verify real revenue lift via A/B tests.',
  },
]
</script>

<style scoped>
.home { min-height: 100vh; color: var(--text-primary); }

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

.nav-links-public { display: flex; gap: 24px; }
.pub-link { font-size: 13px; font-weight: 600; color: var(--text-secondary); transition: color 0.15s; }
.pub-link:hover { color: var(--primary); }
.nav-actions { display: flex; align-items: center; gap: 10px; }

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
.btn-ghost:hover { background: var(--surface-2); color: var(--text-primary); }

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
.btn-primary:hover { background: var(--primary-dark); transform: translateY(-1px); }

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
.btn-outline:hover { border-color: var(--primary); background: var(--primary-light); }
.btn-lg { font-size: 14px; padding: 12px 20px; }

.container { max-width: 1200px; margin: 0 auto; padding: 0 24px 80px; }

.hero { max-width: 780px; margin: 0 auto; padding: 68px 0 44px; text-align: center; }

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
  margin-bottom: 20px;
}

.pill-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--primary); }

.hero h1 {
  font-size: clamp(36px, 5vw, 56px);
  font-weight: 800;
  line-height: 1.08;
  letter-spacing: -0.04em;
}

.hero-copy {
  max-width: 600px;
  margin: 18px auto 0;
  font-size: 16.5px;
  line-height: 1.65;
  color: var(--text-secondary);
}

.hero-actions { margin-top: 28px; display: flex; justify-content: center; gap: 12px; flex-wrap: wrap; }

/* Authentic Sidebar + Workspace Preview */
.preview-shell {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  display: grid;
  grid-template-columns: 200px 1fr;
  overflow: hidden;
  margin-bottom: 84px;
}

.preview-sidebar {
  background: var(--surface);
  border-right: 1px solid var(--border);
  padding: 18px 12px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.ps-brand {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12.5px;
  font-weight: 750;
  padding: 0 6px;
}

.ps-nav { display: flex; flex-direction: column; gap: 3px; }
.ps-item {
  font-size: 12px;
  font-weight: 550;
  color: var(--text-secondary);
  padding: 7px 10px;
  border-radius: 8px;
}
.ps-item.active {
  background: var(--primary-light);
  color: var(--primary);
  font-weight: 650;
}

.preview-main {
  background: var(--bg);
  padding: 20px 22px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.p-kicker {
  display: block;
  font-size: 10.5px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--primary);
}

.preview-header strong { font-size: 17px; }

.preview-badge {
  font-size: 12px;
  font-weight: 700;
  padding: 6px 12px;
  border-radius: 8px;
  background: var(--primary);
  color: #ffffff;
}

.preview-kpis {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.p-stat {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 13px 15px;
}

.p-label {
  font-size: 10.5px;
  font-weight: 650;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-muted);
  margin-bottom: 5px;
}

.p-val { font-size: 20px; font-weight: 750; color: var(--text-primary); }
.p-delta { font-size: 11px; font-weight: 600; color: var(--text-secondary); margin-top: 3px; }
.p-delta.pos { color: var(--primary); }
.p-delta.warn { color: var(--warning); }

.preview-grid { display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 14px; }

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
  margin-bottom: 10px;
  font-size: 13px;
}

.p-tag {
  font-size: 11px;
  font-weight: 650;
  padding: 3px 8px;
  border-radius: 6px;
  background: var(--primary-light);
  color: var(--primary);
}

.p-curve { width: 100%; height: 112px; display: block; }
.p-curve-axis {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 4px;
}
.p-curve-axis .best { color: var(--primary); font-weight: 700; }

.p-chat { display: flex; flex-direction: column; gap: 8px; font-size: 12px; }
.p-msg { padding: 9px 12px; border-radius: 10px; line-height: 1.45; }
.p-msg.user { align-self: flex-end; background: var(--primary); color: #ffffff; font-weight: 500; }
.p-msg.bot { background: var(--surface-2); color: var(--text-primary); }

.p-proposal {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  border-radius: 9px;
  border: 1px solid #c5e3d6;
  background: var(--primary-light);
  font-size: 11.5px;
  font-weight: 650;
  color: var(--primary-dark);
}

.p-confirm-chip { padding: 3px 10px; border-radius: 6px; background: var(--primary); color: #ffffff; }

.capabilities-section { margin-bottom: 72px; }
.section-head { max-width: 600px; margin-bottom: 28px; }
.section-kicker { font-size: 11px; font-weight: 750; letter-spacing: 0.08em; text-transform: uppercase; color: var(--primary); margin-bottom: 6px; }
.section-head h2, .workflow-left h2 { font-size: 28px; font-weight: 800; letter-spacing: -0.03em; line-height: 1.18; }

.capabilities-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }

.cap-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 24px;
  box-shadow: var(--shadow-xs);
  transition: border-color 0.15s, box-shadow 0.15s;
}
.cap-card:hover { border-color: var(--border-strong); box-shadow: var(--shadow-sm); }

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

.cap-card h3 { font-size: 16px; font-weight: 700; margin-bottom: 8px; }
.cap-card p { font-size: 13.5px; line-height: 1.55; color: var(--text-secondary); }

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

.workflow-sub { margin-top: 12px; font-size: 14px; line-height: 1.6; color: var(--text-secondary); }
.workflow-steps { list-style: none; display: flex; flex-direction: column; }
.workflow-steps li { display: flex; gap: 18px; padding: 16px 0; border-bottom: 1px solid var(--border); }
.workflow-steps li:first-child { padding-top: 0; }
.workflow-steps li:last-child { border-bottom: 0; padding-bottom: 0; }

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

.workflow-steps strong { display: block; font-size: 14px; margin-bottom: 3px; }
.workflow-steps p { font-size: 13px; color: var(--text-secondary); line-height: 1.45; }

.home-footer { border-top: 1px solid var(--border); background: var(--surface); }
.footer-inner { max-width: 1200px; margin: 0 auto; padding: 20px 24px; display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; }
.brand-footer { display: inline-flex; align-items: center; gap: 8px; font-size: 13px; font-weight: 700; }
.footer-note { font-size: 12px; color: var(--text-muted); }

@media (max-width: 960px) {
  .preview-shell { grid-template-columns: 1fr; }
  .preview-sidebar { display: none; }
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
