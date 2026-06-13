// x2projects Bookmarklet for Firefox Android
(function() {
    const WEBHOOK_URL = 'https://your-webhook-domain.com/receive';

    function getCookie(name) {
        const match = document.cookie.match(new RegExp('(^| )' + name + '=([^;]+)'));
        return match ? match[2] : null;
    }

    const authToken = getCookie('auth_token');
    const cfClearance = getCookie('cf_clearance');

    if (!authToken || !cfClearance) {
        alert('X.com cookies not found. Please log into x.com first.');
        return;
    }

    const payload = {
        url: window.location.href,
        cookies: {
            auth_token: authToken,
            cf_clearance: cfClearance
        }
    };

    fetch(WEBHOOK_URL, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    })
    .then(r => r.json())
    .then(data => alert('Status: ' + data.status + '\n' + data.message))
    .catch(err => alert('Error: ' + err.message));
})();
