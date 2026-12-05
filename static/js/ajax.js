function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        for (const cookie of document.cookie.split(';')) {
            const trimmed = cookie.trim();
            if (trimmed.startsWith(name + '=')) {
                cookieValue = decodeURIComponent(trimmed.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

async function sendAjaxPost(url, payload) {
    const response = await fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken'),
        },
        body: JSON.stringify(payload),
    });

    const data = await response.json().catch(() => ({ error: 'Ошибка ответа сервера' }));

    if (response.status === 401) {
        alert(data.error || 'Необходимо войти в аккаунт');
        if (data.login_url) {
            window.location.href = `${data.login_url}?next=${encodeURIComponent(window.location.pathname)}`;
        }
        return null;
    }

    if (!response.ok) {
        alert(data.error || `Ошибка запроса (${response.status})`);
        return null;
    }

    return data;
}

document.addEventListener('DOMContentLoaded', () => {
    // 1. Лайки / дизлайки вопросов и ответов
    document.querySelectorAll('.js-vote-btn').forEach((btn) => {
        btn.addEventListener('click', async () => {
            const target = btn.dataset.target; // 'question' или 'answer'
            const id = Number(btn.dataset.id);
            const voteType = btn.dataset.type;

            const url = target === 'question' ? '/api/question/vote/' : '/api/answer/vote/';
            const payload = target === 'question'
                ? { question_id: id, vote_type: voteType }
                : { answer_id: id, vote_type: voteType };

            const data = await sendAjaxPost(url, payload);
            if (data && typeof data.rating !== 'undefined') {
                const ratingEl = document.getElementById(`${target}-rating-${id}`);
                if (ratingEl) ratingEl.textContent = data.rating;
            }
        });
    });

    // 2. Отметка правильного ответа
    document.querySelectorAll('.js-correct-checkbox').forEach((checkbox) => {
        checkbox.addEventListener('change', async () => {
            const questionId = Number(checkbox.dataset.questionId);
            const answerId = Number(checkbox.dataset.answerId);

            const data = await sendAjaxPost('/api/answer/correct/', {
                question_id: questionId,
                answer_id: answerId,
            });

            if (data && typeof data.is_correct === 'boolean') {
                checkbox.checked = data.is_correct;
                const label = document.querySelector(`label[for="${checkbox.id}"]`);
                if (label) {
                    label.classList.toggle('text-success', data.is_correct);
                    label.classList.toggle('fw-bold', data.is_correct);
                }
            } else {
                // Откатываем чекбокс при ошибке
                checkbox.checked = !checkbox.checked;
            }
        });
    });
});