/* ====================================================
   SKILLPATH — main.js
   Gemini AI-powered Career Roadmap Generator
   ==================================================== */

const API_BASE = 'http://localhost:8000';

// ---- SCROLL PROGRESS BAR ----
const progressBar = document.createElement('div');
progressBar.className = 'progress-bar';
document.body.prepend(progressBar);
window.addEventListener('scroll', () => {
  const scrolled = window.scrollY / (document.body.scrollHeight - window.innerHeight);
  progressBar.style.width = (scrolled * 100) + '%';
});

// ---- SMOOTH SCROLL ----
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    e.preventDefault();
    document.querySelector(a.getAttribute('href'))?.scrollIntoView({ behavior: 'smooth' });
    document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
    a.classList.add('active');
  });
});

function scrollToGenerate() {
  document.getElementById('generate').scrollIntoView({ behavior: 'smooth' });
}

// ---- TOAST ----
function showToast(msg, duration = 3000) {
  const toast = document.getElementById('toast');
  toast.textContent = msg;
  toast.classList.remove('hidden');
  setTimeout(() => toast.classList.add('hidden'), duration);
}

// ---- PHASE COLOR CYCLING ----
function phaseClass(index) {
  const phases = ['phase-1', 'phase-2', 'phase-3', 'phase-4', 'phase-5'];
  return phases[index % phases.length];
}
function phaseEmoji(index) {
  const emojis = ['🌱', '🔥', '💡', '🚀', '🏆', '⚡', '🎯', '💎', '🌟', '🎨'];
  return emojis[index % emojis.length];
}

// ---- GENERATE ROADMAP ----
async function generateRoadmap() {
  const goal = document.getElementById('goalInput').value.trim();
  const currentRole = document.getElementById('currentRole').value.trim();
  const currentSkills = document.getElementById('currentSkills').value.trim();
  const timeframe = document.getElementById('timeframe').value;
  const focusArea = document.getElementById('focusArea').value.trim();

  if (!goal) {
    showToast('⚠️ Please enter your dream job title!');
    document.getElementById('goalInput').focus();
    return;
  }

  const btn = document.getElementById('generateBtn');
  const btnText = document.getElementById('btnText');
  const btnLoader = document.getElementById('btnLoader');
  btnText.classList.add('hidden');
  btnLoader.classList.remove('hidden');
  btn.disabled = true;

  try {
    const res = await fetch(`${API_BASE}/api/roadmaps/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        goal,
        current_role: currentRole,
        current_skills: currentSkills,
        timeframe,
        focus_area: focusArea
      })
    });

    if (!res.ok) {
      const errText = await res.text();
      throw new Error(`API ${res.status}: ${errText}`);
    }

    const result = await res.json();
    const roadmapData = result.roadmap_data || result;

    renderRoadmap(roadmapData, goal, timeframe, result.slug);
    document.getElementById('roadmapOutput').classList.remove('hidden');
    setTimeout(() => {
      document.getElementById('roadmapOutput').scrollIntoView({ behavior: 'smooth' });
    }, 200);
    showToast('🎉 Your roadmap is ready! Let\'s go!');
  } catch (err) {
    console.error(err);
    showToast('❌ ' + (err.message || 'Something went wrong. Try again!'));
  } finally {
    btnText.classList.remove('hidden');
    btnLoader.classList.add('hidden');
    btn.disabled = false;
  }
}

// ---- RENDER ROADMAP ----
function renderRoadmap(data, goal, timeframe, slug) {
  document.getElementById('roadmapTitle').textContent = data.title || `Your ${goal} Roadmap 🗺️`;
  document.getElementById('roadmapSubtitle').textContent =
    data.summary || `Personalized career roadmap crafted by Gemini AI · ${timeframe || 'Custom timeline'}`;

  const container = document.getElementById('roadmapContent');

  const summaryHTML = `
    <div class="phase-card" style="border-color: rgba(255,214,10,0.4); background: linear-gradient(135deg, #FFFBE0, white);">
      <div class="phase-header" style="cursor:default;">
        <span class="phase-emoji">⭐</span>
        <div class="phase-info">
          <div class="phase-title" style="color:#8B6800;">Your Journey Overview</div>
          <div class="phase-meta" style="color:#B8860B;">Total Duration: ${data.totalDuration || timeframe || 'Custom'}</div>
        </div>
      </div>
      <div class="phase-body" style="display:block; padding-top:0;">
        <p style="font-size:15px; color:#6B6080; line-height:1.7; padding:0 0 4px;">${data.summary || 'Your personalized career journey starts now!'}</p>
      </div>
    </div>`;

  const phasesHTML = (data.phases || []).map((phase, i) => {
    const cls = phaseClass(i);
    const emoji = phaseEmoji(i);
    const milestonesHTML = (phase.milestones || []).map((m, mi) => `
      <li class="milestone-item" id="m-${i}-${mi}">
        <div class="milestone-check" id="chk-${i}-${mi}" onclick="toggleMilestone(${i},${mi})"></div>
        <span class="milestone-text" id="mtxt-${i}-${mi}">${m}</span>
      </li>`).join('');

    const resourcesHTML = (phase.resources || []).map(r => `
      <span class="resource-chip">${r}</span>`).join('');

    return `
      <div class="phase-card ${cls}" style="animation-delay:${i * 0.1}s">
        <div class="phase-header" onclick="togglePhase(this)">
          <span class="phase-emoji">${emoji}</span>
          <div class="phase-info">
            <div class="phase-title">${phase.phase}</div>
            <div class="phase-meta">${phase.duration || ''} · ${phase.goal || ''}</div>
          </div>
          <span class="phase-toggle">⌄</span>
        </div>
        <div class="phase-body">
          <ul class="milestone-list">${milestonesHTML}</ul>
          ${resourcesHTML ? `<div class="resources-section">
            <div class="resources-label">📚 Recommended Resources</div>
            <div class="resource-chips">${resourcesHTML}</div>
          </div>` : ''}
        </div>
      </div>`;
  }).join('');

  container.innerHTML = summaryHTML + phasesHTML;

  const firstPhase = container.querySelectorAll('.phase-card:not(:first-child)')[0];
  if (firstPhase) firstPhase.classList.add('open');

  window._currentRoadmap = { data, goal, timeframe, slug, id: Date.now() };
}

// ---- TOGGLE PHASE ----
function togglePhase(header) {
  header.closest('.phase-card').classList.toggle('open');
}

// ---- TOGGLE MILESTONE ----
function toggleMilestone(phaseIdx, milestoneIdx) {
  const chk = document.getElementById(`chk-${phaseIdx}-${milestoneIdx}`);
  const txt = document.getElementById(`mtxt-${phaseIdx}-${milestoneIdx}`);
  chk.classList.toggle('done');
  txt.classList.toggle('done');
  if (chk.classList.contains('done')) {
    chk.textContent = '✓';
    showToast('✅ Milestone complete! Keep going! 🔥');
  } else {
    chk.textContent = '';
  }
}

// ---- SAVE ROADMAP ----
function saveRoadmap() {
  const rm = window._currentRoadmap;
  if (!rm) return;

  const saved = getSavedRoadmaps();
  const exists = saved.find(r => r.id === rm.id);
  if (!exists) {
    saved.unshift(rm);
    localStorage.setItem('skillpath_roadmaps', JSON.stringify(saved));
    showToast('💾 Roadmap saved to your collection!');
    renderSavedRoadmaps();
  } else {
    showToast('✅ Already saved!');
  }
}

// ---- SHARE ROADMAP ----
function shareRoadmap() {
  const rm = window._currentRoadmap;
  if (!rm) return;
  const text = `🚀 Just generated my ${rm.goal} career roadmap with SkillPath AI! Check it out: ${window.location.href}`;
  if (navigator.share) {
    navigator.share({ title: 'My Career Roadmap', text, url: window.location.href });
  } else {
    navigator.clipboard.writeText(text).then(() => showToast('🔗 Link copied to clipboard!'));
  }
}

// ---- SAVED ROADMAPS ----
function getSavedRoadmaps() {
  try { return JSON.parse(localStorage.getItem('skillpath_roadmaps') || '[]'); }
  catch { return []; }
}

function renderSavedRoadmaps() {
  const saved = getSavedRoadmaps();
  const container = document.getElementById('savedRoadmapsContainer');
  if (!saved.length) {
    container.innerHTML = `<div class="empty-state">
      <div class="empty-icon">🗺️</div>
      <p>No roadmaps yet! Generate your first one above.</p>
      <button class="btn-fire" onclick="scrollToGenerate()">Create First Roadmap 🚀</button>
    </div>`;
    return;
  }

  container.innerHTML = saved.map((rm, i) => `
    <div class="saved-card" onclick="loadSavedRoadmap(${i})">
      <div class="saved-card-emoji">${phaseEmoji(i)}</div>
      <div class="saved-card-title">${rm.data.title || rm.goal}</div>
      <div class="saved-card-meta">${rm.data.phases?.length || 0} phases · ${rm.data.totalDuration || rm.timeframe || 'Custom'}</div>
      <span class="saved-card-tag">📌 Saved</span>
    </div>`).join('');
}

function loadSavedRoadmap(index) {
  const saved = getSavedRoadmaps();
  const rm = saved[index];
  if (!rm) return;
  renderRoadmap(rm.data, rm.goal, rm.timeframe, rm.slug);
  window._currentRoadmap = rm;
  document.getElementById('roadmapOutput').classList.remove('hidden');
  document.getElementById('roadmapOutput').scrollIntoView({ behavior: 'smooth' });
}

// ---- SAMPLE ROADMAP ----
async function loadSampleRoadmap() {
  document.getElementById('goalInput').value = 'Full Stack Developer';
  document.getElementById('currentRole').value = 'Computer Science Student';
  document.getElementById('currentSkills').value = 'HTML, CSS, basic JavaScript';
  document.getElementById('timeframe').value = '6 months';
  document.getElementById('focusArea').value = 'React, Node.js, PostgreSQL, and getting my first job';
  scrollToGenerate();
  setTimeout(() => showToast('✍️ Sample data filled! Hit Generate now 🚀'), 600);
}

// ---- INIT ----
document.addEventListener('DOMContentLoaded', () => {
  renderSavedRoadmaps();

  const observer = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.style.opacity = '1';
        e.target.style.transform = 'translateY(0)';
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.step-card, .generate-card').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(40px)';
    el.style.transition = 'all 0.6s cubic-bezier(0.34, 1.56, 0.64, 1)';
    observer.observe(el);
  });

  document.getElementById('ctaBtn')?.addEventListener('click', scrollToGenerate);
});
