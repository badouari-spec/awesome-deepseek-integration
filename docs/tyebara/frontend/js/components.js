/* TYEBARA — Composants réutilisables */

function scoreColor(s) {
  if (s >= 80) return 'var(--score-top)';
  if (s >= 60) return 'var(--score-bon)';
  if (s >= 40) return 'var(--score-partiel)';
  return 'var(--score-non)';
}

function scoreRing(score, size = 52) {
  const r = (size - 6) / 2, c = size / 2;
  const circ = 2 * Math.PI * r;
  const fill = circ - (score / 100) * circ;
  const col = scoreColor(score);
  return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">
    <circle class="score-track" cx="${c}" cy="${c}" r="${r}" stroke="var(--border)" stroke-width="5"/>
    <circle class="score-fill" cx="${c}" cy="${c}" r="${r}" stroke="${col}" stroke-width="5"
      stroke-dasharray="${circ}" stroke-dashoffset="${fill}"
      style="transform-origin:center; transform:rotate(-90deg)"/>
    <text x="${c}" y="${c+5}" text-anchor="middle" font-size="${size > 50 ? '13' : '11'}"
      font-weight="800" fill="${col}" font-family="Space Grotesk,sans-serif">${Math.round(score)}</text>
  </svg>`;
}

function recBadge(rec) {
  const labels = {
    TOP_MATCH:     '⭐ Top Match',
    BON_MATCH:     '✓ Bon Match',
    MATCH_PARTIEL: '~ Partiel',
    NON_RECOMMANDE:'✗ Non recommandé',
  };
  return `<span class="recommendation-badge rec-${rec}">${labels[rec] || rec}</span>`;
}

function pipelineBadge(status) {
  const labels = {
    nouveau:'Nouveau', examen:'En examen', entretien:'Entretien',
    offre:'Offre', recrute:'Recruté', rejete:'Rejeté',
  };
  return `<span class="pipeline-badge pb-${status}">${labels[status] || status}</span>`;
}

function dimBar(score) {
  return `<div class="dim-bar"><div class="dim-bar-fill" style="width:${score}%;background:${scoreColor(score)}"></div></div>`;
}

function renderReport(match) {
  const dims = [
    ['Compétences techniques',   match.competences_techniques,  '(30%)'],
    ['Expérience pertinente',    match.experience_pertinente,   '(20%)'],
    ['Formation',                match.formation,               '(15%)'],
    ['Culture fit',              match.culture_fit,             '(15%)'],
    ['Potentiel d\'évolution',   match.potentiel_evolution,     '(10%)'],
    ['Communication & Leadership',match.communication_leadership,'(10%)'],
  ];

  const pipelineOpts = ['nouveau','examen','entretien','offre','recrute','rejete'];
  const pipelineSel = pipelineOpts
    .map(o => `<option value="${o}" ${match.pipeline_status===o?'selected':''}>${o.charAt(0).toUpperCase()+o.slice(1)}</option>`)
    .join('');

  return `<div class="report-body">
    <div class="report-header">
      <div class="report-score-big" style="color:${scoreColor(match.global_score)}">${Math.round(match.global_score)}/100</div>
      ${recBadge(match.recommendation)}
      <p style="margin-top:12px;color:var(--text-secondary);font-size:.9rem">${match.justification || ''}</p>
      <div style="display:flex;align-items:center;gap:10px;justify-content:center;margin-top:14px">
        <span style="font-size:.85rem">Pipeline:</span>
        <select class="pipeline-select" id="reportPipelineSel" onchange="updatePipelineFromReport('${match.match_id}',this.value)">
          ${pipelineSel}
        </select>
        ${pipelineBadge(match.pipeline_status)}
      </div>
    </div>

    <div class="dim-grid">
      ${dims.map(([label, score, weight]) => `
        <div class="dim-card">
          <div class="dim-label">${label} <span style="color:var(--text-muted);font-size:.7rem">${weight}</span></div>
          <div class="dim-score" style="color:${scoreColor(score)}">${Math.round(score || 0)}/100</div>
          ${dimBar(score || 0)}
        </div>`).join('')}
    </div>

    ${match.points_forts?.length ? `
    <div class="report-section">
      <h4>✅ Points forts</h4>
      <ul class="report-list">${match.points_forts.map(p=>`<li>${p}</li>`).join('')}</ul>
    </div>` : ''}

    ${match.points_faibles?.length ? `
    <div class="report-section">
      <h4>⚠️ Points faibles / Lacunes</h4>
      <ul class="report-list">${match.points_faibles.map(p=>`<li>${p}</li>`).join('')}</ul>
    </div>` : ''}

    ${match.questions_entretien?.length ? `
    <div class="report-section">
      <h4>💬 Questions d'entretien suggérées</h4>
      <ul class="report-list">${match.questions_entretien.map(q=>`<li>${q}</li>`).join('')}</ul>
    </div>` : ''}

    ${match.plan_onboarding?.length ? `
    <div class="report-section">
      <h4>🚀 Plan d'intégration recommandé</h4>
      <ul class="report-list">${match.plan_onboarding.map(p=>`<li>${p}</li>`).join('')}</ul>
    </div>` : ''}

    ${match.notes ? `
    <div class="report-section">
      <h4>📝 Notes recruteur</h4>
      <div class="card-inset" style="font-size:.875rem">${match.notes}</div>
    </div>` : ''}
  </div>`;
}
