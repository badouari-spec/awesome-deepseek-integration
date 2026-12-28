/* TYEBARA — Application principale */
'use strict';

// ── State ─────────────────────────────────────────────────────────
let state = {
  cvs: [], jobs: [], matches: [], stats: null, settings: null,
  currentView: 'dashboard', pollingId: null,
};

// ── Toast ─────────────────────────────────────────────────────────
function toast(msg, type = 'info') {
  const c = document.getElementById('toastContainer');
  const t = document.createElement('div');
  t.className = `toast toast-${type}`;
  t.textContent = msg;
  c.appendChild(t);
  setTimeout(() => t.remove(), 3500);
}

// ── View switcher ─────────────────────────────────────────────────
function switchView(name) {
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  document.getElementById(`view-${name}`)?.classList.add('active');
  document.querySelector(`[data-view="${name}"]`)?.classList.add('active');
  state.currentView = name;
  const titles = {
    dashboard:'Tableau de bord', cvs:'CVs & Candidats', jobs:'Fiches de Poste',
    matching:'Matching IA', pipeline:'Pipeline ATS', passport:'Career Passport', settings:'Paramètres IA',
  };
  document.getElementById('pageTitle').textContent = titles[name] || name;
  if (name === 'dashboard') loadDashboard();
  if (name === 'cvs')      loadCVs();
  if (name === 'jobs')     loadJobs();
  if (name === 'matching') loadMatchingView();
  if (name === 'pipeline') loadKanban();
  if (name === 'passport') loadPassportView();
  if (name === 'settings') loadSettings();
}

function closeModal(id) { document.getElementById(id).classList.remove('open'); }
function openModal(id)  { document.getElementById(id).classList.add('open'); }

// ── LLM status check ──────────────────────────────────────────────
async function checkLLMStatus() {
  try {
    const h = await API.healthCheck();
    const dot = document.querySelector('.status-dot');
    const lbl = document.querySelector('.llm-status span');
    if (h.ollama === 'ok') {
      dot.className = 'status-dot online';
      lbl.textContent = `${h.count} modèle(s) chargé(s)`;
      document.getElementById('aiBadge').title = h.models?.join(', ') || '';
    } else {
      dot.className = 'status-dot offline';
      lbl.textContent = 'Ollama hors-ligne';
    }
  } catch {}
}

// ── Dashboard ─────────────────────────────────────────────────────
async function loadDashboard() {
  try {
    const stats = await API.getStats();
    state.stats = stats;
    document.getElementById('statCVs').textContent    = stats.nb_cvs;
    document.getElementById('statJobs').textContent   = stats.nb_jobs;
    document.getElementById('statMatches').textContent= stats.nb_matches;
    document.getElementById('statTop').textContent    = stats.nb_top;

    // Derniers matchs
    const listEl = document.getElementById('recentMatchesList');
    if (!stats.recent_matches?.length) {
      listEl.innerHTML = `<div class="empty-state"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg><p>Aucune analyse. Lancez votre premier matching !</p></div>`;
    } else {
      listEl.innerHTML = `
        <div class="match-row" style="font-size:.78rem;color:var(--text-muted);font-weight:600;border-bottom:2px solid var(--border)">
          <span>Candidat</span><span>Poste</span><span>Score</span><span>Recommandation</span><span>Pipeline</span><span></span>
        </div>
        ${stats.recent_matches.map(m => `
          <div class="match-row" onclick="showMatchReport('${m.match_id}')">
            <span class="match-name">${m.cv_name || '—'}</span>
            <span class="match-job">${m.job_title || '—'}</span>
            <span class="score-pill">${scoreRing(m.global_score || 0, 36)}</span>
            <span>${recBadge(m.recommendation)}</span>
            <span>${pipelineBadge(m.pipeline_status)}</span>
            <span>→</span>
          </div>`).join('')}`;
    }

    // Pipeline bars
    const pipelineEl = document.getElementById('pipelineBars');
    const labels = {nouveau:'Nouveau',examen:'Examen',entretien:'Entretien',offre:'Offre',recrute:'Recruté',rejete:'Rejeté'};
    const colors  = {nouveau:'#3B82F6',examen:'#D97706',entretien:'#8B5CF6',offre:'#EA580C',recrute:'#16A34A',rejete:'#DC2626'};
    const total = stats.nb_matches || 1;
    const pipeline = stats.pipeline || {};
    pipelineEl.innerHTML = Object.entries(labels).map(([k, l]) => {
      const n = pipeline[k] || 0;
      return `<div class="pipeline-bar">
        <div class="bar-label">${l}</div>
        <div class="bar-track"><div class="bar-fill" style="width:${(n/total*100).toFixed(1)}%;background:${colors[k]}"></div></div>
        <div class="bar-count">${n}</div>
      </div>`;
    }).join('');
  } catch (e) { toast('Erreur chargement dashboard', 'error'); }
}

// ── CVs ───────────────────────────────────────────────────────────
async function loadCVs() {
  try {
    state.cvs = await API.listCVs();
    renderCVList(state.cvs);
    document.getElementById('cvCount').textContent = state.cvs.length;
  } catch (e) { toast('Erreur chargement CVs', 'error'); }
}

function renderCVList(cvs) {
  const el = document.getElementById('cvList');
  if (!cvs.length) {
    el.innerHTML = `<div class="empty-state" style="grid-column:1/-1"><svg viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 00-2 2v16h16V8z"/></svg><p>Aucun CV. Uploadez vos premiers CVs !</p></div>`;
    return;
  }
  el.innerHTML = cvs.map(cv => {
    const info = cv.structured || {};
    const name = info.nom || cv.filename || 'Candidat';
    const title = info.titre_professionnel || '';
    const skills = (info.competences_techniques || []).slice(0, 5);
    return `<div class="cv-card" onclick="showCVDetail('${cv.cv_id}')">
      <div class="cv-card-name">${name}</div>
      ${title ? `<div class="cv-card-file" style="color:var(--text-secondary)">${title}</div>` : ''}
      <div class="cv-card-file">${cv.filename || ''}</div>
      ${skills.length ? `<div class="cv-card-skills">${skills.map(s=>`<span class="skill-pill">${s}</span>`).join('')}</div>` : ''}
      <div class="cv-card-actions">
        <button class="btn btn-sm btn-primary" onclick="event.stopPropagation();launchMatchForCV('${cv.cv_id}')">Matcher</button>
        <button class="btn btn-sm btn-danger"  onclick="event.stopPropagation();deleteCV('${cv.cv_id}')">Suppr.</button>
      </div>
    </div>`;
  }).join('');
}

async function deleteCV(id) {
  if (!confirm('Supprimer ce CV ?')) return;
  try {
    await API.deleteCV(id);
    toast('CV supprimé', 'success');
    loadCVs();
  } catch { toast('Erreur suppression', 'error'); }
}

function launchMatchForCV(cvId) {
  switchView('matching');
  setTimeout(() => {
    const cb = document.querySelector(`[data-cv-id="${cvId}"] input`);
    if (cb) cb.checked = true;
  }, 300);
}

function showCVDetail(id) {
  const cv = state.cvs.find(c => c.cv_id === id);
  if (!cv) return;
  const info = cv.structured || {};
  const name = info.nom || cv.filename;
  document.getElementById('reportModalTitle').textContent = name;
  document.getElementById('reportContent').innerHTML = `
    <div class="report-body">
      <div class="report-header">
        <strong>${name}</strong>
        ${info.titre_professionnel ? `<div style="color:var(--text-secondary)">${info.titre_professionnel}</div>` : ''}
        ${info.email ? `<div>${info.email}</div>` : ''}
      </div>
      ${info.summary ? `<div class="report-section"><h4>Résumé</h4><div class="card-inset">${info.summary}</div></div>` : ''}
      ${(info.competences_techniques||[]).length ? `
        <div class="report-section"><h4>Compétences techniques</h4>
          <div style="display:flex;flex-wrap:wrap;gap:6px">
            ${info.competences_techniques.map(s=>`<span class="skill-pill">${s}</span>`).join('')}
          </div>
        </div>` : ''}
      ${(info.experience||[]).length ? `
        <div class="report-section"><h4>Expérience</h4>
          <ul class="report-list">
            ${info.experience.map(e=>`<li><strong>${e.poste}</strong> — ${e.entreprise} (${e.duree||''})</li>`).join('')}
          </ul>
        </div>` : ''}
      ${(info.formation||[]).length ? `
        <div class="report-section"><h4>Formation</h4>
          <ul class="report-list">
            ${info.formation.map(f=>`<li>${f.diplome} — ${f.etablissement} ${f.annee||''}</li>`).join('')}
          </ul>
        </div>` : ''}
    </div>`;
  openModal('reportModal');
}

// Upload CVs
document.getElementById('cvFiles').addEventListener('change', async (e) => {
  const files = e.target.files;
  if (!files.length) return;
  const form = new FormData();
  for (const f of files) form.append('files', f);
  try {
    toast(`Upload de ${files.length} CV(s)...`, 'info');
    await API.uploadCVs(form);
    toast(`${files.length} CV(s) ajouté(s) avec succès !`, 'success');
    loadCVs();
    e.target.value = '';
  } catch (err) { toast('Erreur upload: ' + err.message, 'error'); }
});

// Drag & drop
const zone = document.getElementById('uploadZone');
zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('drag'); });
zone.addEventListener('dragleave', () => zone.classList.remove('drag'));
zone.addEventListener('drop', async e => {
  e.preventDefault(); zone.classList.remove('drag');
  const files = e.dataTransfer.files;
  if (!files.length) return;
  const form = new FormData();
  for (const f of files) form.append('files', f);
  try {
    toast(`Upload de ${files.length} CV(s)...`, 'info');
    await API.uploadCVs(form);
    toast(`${files.length} CV(s) ajouté(s) !`, 'success');
    loadCVs();
  } catch (err) { toast('Erreur: ' + err.message, 'error'); }
});

// CV Search
document.getElementById('cvSearch').addEventListener('input', e => {
  const q = e.target.value.toLowerCase();
  const filtered = state.cvs.filter(cv => {
    const info = cv.structured || {};
    const text = [cv.filename, info.nom, info.titre_professionnel, ...(info.competences_techniques||[])].join(' ').toLowerCase();
    return text.includes(q);
  });
  renderCVList(filtered);
});

// ── Jobs ──────────────────────────────────────────────────────────
async function loadJobs() {
  try {
    state.jobs = await API.listJobs();
    renderJobList(state.jobs);
    document.getElementById('jobCount').textContent = state.jobs.length;
  } catch { toast('Erreur chargement postes', 'error'); }
}

function renderJobList(jobs) {
  const el = document.getElementById('jobList');
  if (!jobs.length) {
    el.innerHTML = `<div class="empty-state" style="grid-column:1/-1"><svg viewBox="0 0 24 24"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 00-2-2h-4a2 2 0 00-2 2v16"/></svg><p>Aucun poste. Créez votre première fiche !</p></div>`;
    return;
  }
  el.innerHTML = jobs.map(j => `
    <div class="job-card" onclick="editJob('${j.job_id}')">
      <div class="job-card-title">${j.title}</div>
      <div class="job-card-meta">
        ${j.location ? `<span class="meta-pill"><svg viewBox="0 0 24 24"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 1118 0z"/><circle cx="12" cy="10" r="3"/></svg>${j.location}</span>` : ''}
        <span class="meta-pill"><svg viewBox="0 0 24 24"><rect x="2" y="7" width="20" height="14" rx="2"/></svg>${j.contract_type||'CDI'}</span>
        ${j.experience_min ? `<span class="meta-pill"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>${j.experience_min}+ ans</span>` : ''}
      </div>
      <div style="font-size:.8rem;color:var(--text-muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:100%">
        ${(j.description||'').slice(0, 120)}…
      </div>
      <div style="display:flex;gap:8px;margin-top:4px">
        <button class="btn btn-sm btn-primary" onclick="event.stopPropagation();goMatchJob('${j.job_id}')">Matcher des CVs</button>
        <button class="btn btn-sm btn-danger"  onclick="event.stopPropagation();deleteJob('${j.job_id}')">Suppr.</button>
      </div>
    </div>`).join('');
}

document.getElementById('newJobBtn').addEventListener('click', () => {
  document.getElementById('jobModalTitle').textContent = 'Nouvelle fiche de poste';
  document.getElementById('jobForm').reset();
  document.getElementById('jobForm').dataset.editId = '';
  openModal('jobModal');
});

function editJob(id) {
  const j = state.jobs.find(x => x.job_id === id);
  if (!j) return;
  document.getElementById('jobModalTitle').textContent = 'Modifier la fiche';
  document.getElementById('jobTitle').value    = j.title;
  document.getElementById('jobDesc').value     = j.description;
  document.getElementById('jobContract').value = j.contract_type||'CDI';
  document.getElementById('jobLocation').value = j.location||'';
  document.getElementById('jobExpMin').value   = j.experience_min||0;
  document.getElementById('jobSalary').value   = j.salary_range||'';
  document.getElementById('jobForm').dataset.editId = id;
  openModal('jobModal');
}

document.getElementById('jobForm').addEventListener('submit', async e => {
  e.preventDefault();
  const payload = {
    title:         document.getElementById('jobTitle').value,
    description:   document.getElementById('jobDesc').value,
    contract_type: document.getElementById('jobContract').value,
    location:      document.getElementById('jobLocation').value,
    experience_min: parseInt(document.getElementById('jobExpMin').value)||0,
    salary_range:  document.getElementById('jobSalary').value,
  };
  const editId = e.target.dataset.editId;
  try {
    if (editId) await API.updateJob(editId, payload);
    else        await API.createJob(payload);
    toast(editId ? 'Fiche mise à jour' : 'Fiche créée !', 'success');
    closeModal('jobModal');
    loadJobs();
  } catch (err) { toast('Erreur: ' + err.message, 'error'); }
});

async function deleteJob(id) {
  if (!confirm('Supprimer ce poste ?')) return;
  try { await API.deleteJob(id); toast('Poste supprimé', 'success'); loadJobs(); }
  catch { toast('Erreur suppression', 'error'); }
}

function goMatchJob(jobId) {
  switchView('matching');
  setTimeout(() => {
    const sel = document.getElementById('matchingJobSelect');
    if (sel) sel.value = jobId;
  }, 300);
}

// ── Matching ──────────────────────────────────────────────────────
async function loadMatchingView() {
  if (!state.cvs.length)  state.cvs  = await API.listCVs().catch(() => []);
  if (!state.jobs.length) state.jobs = await API.listJobs().catch(() => []);

  // Populate job select
  const sel = document.getElementById('matchingJobSelect');
  sel.innerHTML = '<option value="">— Sélectionner un poste —</option>' +
    state.jobs.map(j => `<option value="${j.job_id}">${j.title}</option>`).join('');

  // Filter select for results
  const fsel = document.getElementById('filterJobMatching');
  fsel.innerHTML = '<option value="">Tous les postes</option>' +
    state.jobs.map(j => `<option value="${j.job_id}">${j.title}</option>`).join('');
  fsel.onchange = () => loadMatchResults(fsel.value || null);

  // CV checkboxes
  const cbList = document.getElementById('cvCheckboxList');
  cbList.innerHTML = state.cvs.map(cv => {
    const info = cv.structured || {};
    const name = info.nom || cv.filename;
    return `<label class="cv-checkbox-item" data-cv-id="${cv.cv_id}">
      <input type="checkbox" value="${cv.cv_id}">
      <span>${name}</span>
    </label>`;
  }).join('');

  loadMatchResults();
}

async function loadMatchResults(jobId = null) {
  try {
    state.matches = await API.listMatches(jobId);
    renderMatchResults(state.matches);
    startPolling();
  } catch { toast('Erreur chargement matchs', 'error'); }
}

function renderMatchResults(matches) {
  const el = document.getElementById('matchResults');
  if (!matches.length) {
    el.innerHTML = `<div class="empty-state"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg><p>Aucun résultat. Lancez une analyse !</p></div>`;
    return;
  }
  el.innerHTML = `
    <div class="match-result-card" style="font-size:.78rem;color:var(--text-muted);font-weight:600;background:var(--bg-hover)">
      <span>Score</span><span>Candidat</span><span>Poste</span><span>Recommandation</span><span>Pipeline</span><span>Actions</span>
    </div>
    ${matches.map(m => {
      const pending = m.status === 'pending';
      return `<div class="match-result-card" onclick="${pending ? '' : `showMatchReport('${m.match_id}')`}">
        <div class="score-circle">${pending ? '<div class="spinner"></div>' : scoreRing(m.global_score||0)}</div>
        <span>${m.cv_name || '—'}</span>
        <span style="color:var(--text-muted)">${m.job_title||'—'}</span>
        <span>${pending ? '<span class="badge badge-warning">En cours...</span>' : recBadge(m.recommendation)}</span>
        <span>${pipelineBadge(m.pipeline_status)}</span>
        <span style="display:flex;gap:6px">
          ${!pending ? `<button class="btn btn-sm btn-primary" onclick="event.stopPropagation();showMatchReport('${m.match_id}')">Rapport</button>` : ''}
          <button class="btn btn-sm btn-danger" onclick="event.stopPropagation();deleteMatchRow('${m.match_id}')">✕</button>
        </span>
      </div>`;
    }).join('')}`;
}

document.getElementById('launchMatchBtn').addEventListener('click', async () => {
  const jobId  = document.getElementById('matchingJobSelect').value;
  const cvIds  = [...document.querySelectorAll('#cvCheckboxList input:checked')].map(c => c.value);
  if (!jobId)         { toast('Sélectionnez un poste', 'error'); return; }
  if (!cvIds.length)  { toast('Sélectionnez au moins un CV', 'error'); return; }
  try {
    toast(`Lancement du matching pour ${cvIds.length} CV(s)...`, 'info');
    await API.createMatches({ cv_ids: cvIds, job_id: jobId });
    toast('Analyse IA lancée !', 'success');
    loadMatchResults(jobId);
  } catch (err) { toast('Erreur: ' + err.message, 'error'); }
});

async function deleteMatchRow(id) {
  try { await API.deleteMatch(id); toast('Supprimé', 'success'); loadMatchResults(); }
  catch { toast('Erreur', 'error'); }
}

// Polling pour les matches en cours
function startPolling() {
  if (state.pollingId) clearInterval(state.pollingId);
  const hasPending = state.matches.some(m => m.status === 'pending');
  if (!hasPending) return;
  state.pollingId = setInterval(async () => {
    const jobId = document.getElementById('filterJobMatching')?.value || null;
    state.matches = await API.listMatches(jobId).catch(() => state.matches);
    renderMatchResults(state.matches);
    if (!state.matches.some(m => m.status === 'pending')) {
      clearInterval(state.pollingId);
      loadDashboard();
    }
  }, 3000);
}

// ── Match Report ──────────────────────────────────────────────────
async function showMatchReport(id) {
  try {
    const match = await API.getMatch(id);
    document.getElementById('reportModalTitle').textContent =
      `${match.cv_name || 'CV'} → ${match.job_title || 'Poste'}`;
    document.getElementById('reportContent').innerHTML = renderReport(match);
    openModal('reportModal');
  } catch (err) { toast('Erreur: ' + err.message, 'error'); }
}

async function updatePipelineFromReport(matchId, status) {
  try {
    await API.updatePipeline(matchId, { pipeline_status: status });
    toast(`Pipeline mis à jour : ${status}`, 'success');
    loadMatchResults();
    loadKanban();
  } catch {}
}

// Quick match button
document.getElementById('quickMatchBtn').addEventListener('click', () => switchView('matching'));

// ── Kanban ────────────────────────────────────────────────────────
async function loadKanban() {
  try {
    if (!state.jobs.length) state.jobs = await API.listJobs().catch(() => []);
    const sel = document.getElementById('filterJobKanban');
    sel.innerHTML = '<option value="">Tous les postes</option>' +
      state.jobs.map(j => `<option value="${j.job_id}">${j.title}</option>`).join('');
    sel.onchange = loadKanban;

    const jobId = sel.value || null;
    state.matches = await API.listMatches(jobId);

    const cols = {
      nouveau:   { label:'Nouveau',   cards:[] },
      examen:    { label:'En examen', cards:[] },
      entretien: { label:'Entretien', cards:[] },
      offre:     { label:'Offre',     cards:[] },
      recrute:   { label:'Recruté',   cards:[] },
      rejete:    { label:'Rejeté',    cards:[] },
    };
    for (const m of state.matches) {
      const s = m.pipeline_status || 'nouveau';
      if (cols[s]) cols[s].cards.push(m);
    }

    const board = document.getElementById('kanbanBoard');
    board.innerHTML = Object.entries(cols).map(([status, {label, cards}]) => `
      <div class="kanban-col col-${status}">
        <div class="kanban-col-header">
          <span>${label}</span>
          <span>${cards.length}</span>
        </div>
        <div class="kanban-cards">
          ${cards.length ? cards.map(m => `
            <div class="kanban-card" onclick="showMatchReport('${m.match_id}')">
              <div class="kanban-card-name">${m.cv_name||'—'}</div>
              <div class="kanban-card-job">${m.job_title||'—'}</div>
              <div class="kanban-card-score">
                ${scoreRing(m.global_score||0, 36)}
                ${recBadge(m.recommendation||'—')}
              </div>
              <div style="margin-top:8px;display:flex;gap:4px;flex-wrap:wrap">
                ${Object.keys(cols).filter(s=>s!==status).map(s =>
                  `<button class="kanban-move" onclick="event.stopPropagation();moveKanban('${m.match_id}','${s}')">${s}</button>`
                ).join('')}
              </div>
            </div>`).join('')
          : `<div class="empty-state" style="padding:20px"><p style="font-size:.8rem">Vide</p></div>`}
        </div>
      </div>`).join('');
  } catch (e) { toast('Erreur Kanban', 'error'); }
}

async function moveKanban(matchId, status) {
  try {
    await API.updatePipeline(matchId, { pipeline_status: status });
    loadKanban();
  } catch { toast('Erreur déplacement', 'error'); }
}

// ── Passport ──────────────────────────────────────────────────────
async function loadPassportView() {
  if (!state.cvs.length) state.cvs = await API.listCVs().catch(() => []);
  const sel = document.getElementById('passportCvSelect');
  sel.innerHTML = '<option value="">— Sélectionner —</option>' +
    state.cvs.map(cv => {
      const name = (cv.structured||{}).nom || cv.filename;
      return `<option value="${cv.cv_id}">${name}</option>`;
    }).join('');
}

document.getElementById('genPassportBtn').addEventListener('click', async () => {
  const cvId = document.getElementById('passportCvSelect').value;
  if (!cvId) { toast('Sélectionnez un CV', 'error'); return; }
  const cv = state.cvs.find(c => c.cv_id === cvId);
  if (!cv) return;
  const result = document.getElementById('passportResult');
  result.innerHTML = '<div class="loading"><div class="spinner"></div> Analyse IA en cours...</div>';
  result.classList.remove('hidden');
  // Affichage des données structurées du CV sous forme de passport
  const info = cv.structured || {};
  const name = info.nom || cv.filename;
  result.innerHTML = `
    <div style="text-align:center;margin-bottom:20px">
      <div style="font-size:3rem;font-weight:800;color:var(--brand-primary);font-family:'Space Grotesk',sans-serif">
        ${info.career_score || '—'}
      </div>
      <div style="color:var(--text-muted)">Career Score</div>
    </div>
    <h3 style="margin-bottom:12px">${name}</h3>
    ${info.titre_professionnel ? `<p style="color:var(--text-secondary)">${info.titre_professionnel}</p>` : ''}
    ${(info.competences_techniques||[]).length ? `
      <div class="report-section">
        <h4>Compétences clés</h4>
        <div style="display:flex;flex-wrap:wrap;gap:6px">
          ${info.competences_techniques.slice(0,15).map(s=>`<span class="skill-pill">${s}</span>`).join('')}
        </div>
      </div>` : ''}
    ${info.summary ? `<div class="report-section"><h4>Profil</h4><div class="card-inset">${info.summary}</div></div>` : ''}
    <div class="info-box" style="margin-top:16px">
      🚀 <strong>Fonctionnalité Career Score avancée</strong> disponible dans TYEBARA Pro — analyse multi-dimensionnelle, recommandations de formation, et passeport numérique partageable.
    </div>`;
});

// ── Settings ──────────────────────────────────────────────────────
async function loadSettings() {
  try {
    const s = await API.getSettings();
    state.settings = s;
    document.getElementById('modelName').textContent = s.llm_model || 'IA Local';
    document.getElementById('settProvider').value = s.llm_provider || 'ollama';

    const modelSel = document.getElementById('settModel');
    const models = s.provider_models?.[s.llm_provider] || s.ollama_models || [];
    modelSel.innerHTML = models.map(m => `<option ${m === s.llm_model ? 'selected' : ''} value="${m}">${m}</option>`).join('');

    // Ollama status
    const h = await API.healthCheck();
    const statusEl = document.getElementById('ollamaStatus');
    statusEl.textContent = h.ollama === 'ok' ? `✓ Connecté (${h.count} modèles)` : '✗ Hors-ligne';
    statusEl.className   = `badge ${h.ollama === 'ok' ? 'badge-success' : 'badge-error'}`;

    const listEl = document.getElementById('ollamaModelsList');
    listEl.innerHTML = (h.models||[]).map(m =>
      `<span class="model-pill ${m === s.llm_model ? 'active' : ''}">${m}</span>`
    ).join('');
  } catch {}
}

// ── Nav ───────────────────────────────────────────────────────────
document.querySelectorAll('.nav-item[data-view]').forEach(item => {
  item.addEventListener('click', e => {
    e.preventDefault();
    switchView(item.dataset.view);
    if (window.innerWidth <= 768) document.getElementById('sidebar').classList.remove('open');
  });
});

document.getElementById('menuToggle').addEventListener('click', () => {
  document.getElementById('sidebar').classList.toggle('open');
});

// ── Init ──────────────────────────────────────────────────────────
(async () => {
  await checkLLMStatus();
  switchView('dashboard');
  setInterval(checkLLMStatus, 30000);
})();
