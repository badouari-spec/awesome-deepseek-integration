/* TYEBARA — API Client */
const API = (() => {
  const BASE = '';

  async function request(method, path, body = null, isForm = false) {
    const opts = { method, headers: {} };
    if (body && !isForm) {
      opts.headers['Content-Type'] = 'application/json';
      opts.body = JSON.stringify(body);
    } else if (isForm) {
      opts.body = body; // FormData
    }
    const res = await fetch(BASE + path, opts);
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || `HTTP ${res.status}`);
    }
    if (res.status === 204) return null;
    return res.json();
  }

  return {
    // CVs
    uploadCVs:    (form) => request('POST', '/api/cvs/upload', form, true),
    listCVs:      ()     => request('GET',  '/api/cvs/'),
    getCV:        (id)   => request('GET',  `/api/cvs/${id}`),
    deleteCV:     (id)   => request('DELETE',`/api/cvs/${id}`),

    // Jobs
    createJob:    (data) => request('POST', '/api/jobs/', data),
    listJobs:     ()     => request('GET',  '/api/jobs/'),
    getJob:       (id)   => request('GET',  `/api/jobs/${id}`),
    updateJob:    (id, d)=> request('PUT',  `/api/jobs/${id}`, d),
    deleteJob:    (id)   => request('DELETE',`/api/jobs/${id}`),

    // Matching
    createMatches:(data) => request('POST', '/api/matching/', data),
    listMatches:  (jobId)=> request('GET',  '/api/matching/' + (jobId ? `?job_id=${jobId}` : '')),
    getMatch:     (id)   => request('GET',  `/api/matching/${id}`),
    updatePipeline:(id,d)=> request('PATCH',`/api/matching/${id}/pipeline`, d),
    deleteMatch:  (id)   => request('DELETE',`/api/matching/${id}`),
    getStats:     ()     => request('GET',  '/api/matching/stats/overview'),

    // Settings
    getSettings:  ()     => request('GET',  '/api/settings/'),
    healthCheck:  ()     => request('GET',  '/api/settings/health'),
  };
})();
