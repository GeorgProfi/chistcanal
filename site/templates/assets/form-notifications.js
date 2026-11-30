(function () {
    'use strict';
    var script = document.currentScript;
    var endpoint = script && script.getAttribute('data-notify-endpoint');
    if (!endpoint || !window.fetch) return;
    var submitted = new WeakMap();
    var delivered = new Set();
    var tokenPromise;

    function token() {
        if (!tokenPromise) {
            tokenPromise = fetch(endpoint, { credentials: 'same-origin', cache: 'no-store' })
                .then(function (response) { if (!response.ok) throw new Error('token'); return response.json(); })
                .catch(function (error) { tokenPromise = null; throw error; });
        }
        return tokenPromise;
    }
    function capture(form) {
        var values = form.values();
        function field(name, max) {
            var value = values[name];
            return String(Array.isArray(value) ? (value[0] || '') : (value || '')).slice(0, max);
        }
        return { phone: field('CONTACT_PHONE', 40), name: field('CONTACT_NAME', 120),
            comment: field('CONTACT_COMMENTS', 2000), path: location.pathname, form_id: '4' };
    }
    function validForm(form) { return form && form.identification && String(form.identification.id) === '4' && typeof form.values === 'function'; }

    window.addEventListener('b24:form:submit', function (event) {
        var form = event.detail && event.detail.object;
        if (!validForm(form)) return;
        try { submitted.set(form, capture(form)); token().catch(function () {}); } catch (error) { /* CRM submission is never blocked. */ }
    });
    window.addEventListener('b24:form:send:error', function (event) {
        if (event.detail && event.detail.object) submitted.delete(event.detail.object);
    });
    window.addEventListener('b24:form:send:success', function (event) {
        var detail = event.detail || {};
        var form = detail.object;
        if (!validForm(form) || !detail.data || !detail.data.resultId) return;
        var resultId = String(detail.data.resultId);
        if (delivered.has(resultId)) return;
        var payload;
        try { payload = submitted.get(form) || capture(form); } catch (error) { return; }
        submitted.delete(form);
        payload.result_id = resultId;
        delivered.add(resultId);
        function send(attempt) {
            return token().then(function (csrf) {
                var body = new URLSearchParams(payload);
                body.set(csrf.name, csrf.value);
                return fetch(endpoint, { method: 'POST', credentials: 'same-origin', cache: 'no-store', keepalive: true, body: body });
            }).then(function (response) {
                if (response.status === 403) tokenPromise = null;
                if (!response.ok) {
                    var error = new Error('notification');
                    error.retryable = response.status === 403 || response.status >= 500;
                    throw error;
                }
            }).catch(function (error) {
                if (attempt < 2 && error.retryable !== false) {
                    return new Promise(function (resolve) { setTimeout(resolve, (attempt + 1) * 2000); }).then(function () { return send(attempt + 1); });
                }
                // Do not expose customer fields or change Bitrix's successful submission state.
                console.warn('Уведомление Telegram не доставлено. Заявка сохранена в Битрикс24.');
            });
        }
        send(0);
    });
}());
