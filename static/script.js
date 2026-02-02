let isDebouncing = false;

function sendFeedback(type) {
    if (isDebouncing) return;
    
    isDebouncing = true;
    const buttons = document.querySelectorAll('.feedback-btn');
    buttons.forEach(btn => btn.disabled = true);

    fetch('/submit_feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ satisfacao: type })
    })
    .then(response => response.json())
    .then(data => {
        const modal = document.getElementById('thanks-modal');
        modal.style.display = 'flex';
        
        // Reduzi o tempo para 1.5 segundos para maior rapidez no sistema
        setTimeout(() => {
            modal.style.display = 'none';
            buttons.forEach(btn => btn.disabled = false);
            isDebouncing = false;
        }, 1500);
    })
    .catch(err => {
        console.error(err);
        buttons.forEach(btn => btn.disabled = false);
        isDebouncing = false;
    });
}
