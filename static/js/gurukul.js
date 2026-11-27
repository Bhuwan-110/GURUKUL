/**
 * GuRuKuL शिक्षा — Global JavaScript
 * Handles Theme Toggling (with zero-flash persistence), Lucide Icons,
 * Language Switching, and UI Enhancements.
 */

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initLucideIcons();
  initAlerts();
  initExamTimers();
});

/**
 * Theme Initializer and Toggle
 */
function initTheme() {
  const themeToggleBtns = document.querySelectorAll('.theme-toggle-btn');
  const currentTheme = document.documentElement.getAttribute('data-theme') || 'light';
  
  updateThemeIcons(currentTheme);

  themeToggleBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const activeTheme = document.documentElement.getAttribute('data-theme') || 'light';
      const newTheme = activeTheme === 'dark' ? 'light' : 'dark';
      
      document.documentElement.setAttribute('data-theme', newTheme);
      localStorage.setItem('gurukul-theme', newTheme);
      document.cookie = `gurukul_theme=${newTheme};path=/;max-age=31536000`;
      
      updateThemeIcons(newTheme);

      // Notify optional backend preference update if user is authenticated
      if (document.body.dataset.userAuth === 'true') {
        fetch('/accounts/update-theme/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
          },
          body: JSON.stringify({ theme: newTheme })
        }).catch(() => {});
      }
    });
  });
}

function updateThemeIcons(theme) {
  const sunIcons = document.querySelectorAll('.theme-icon-sun');
  const moonIcons = document.querySelectorAll('.theme-icon-moon');
  
  if (theme === 'dark') {
    sunIcons.forEach(el => el.classList.remove('d-none'));
    moonIcons.forEach(el => el.classList.add('d-none'));
  } else {
    sunIcons.forEach(el => el.classList.add('d-none'));
    moonIcons.forEach(el => el.classList.remove('d-none'));
  }
}

/**
 * Lucide Icons initializer
 */
function initLucideIcons() {
  if (window.lucide && typeof window.lucide.createIcons === 'function') {
    window.lucide.createIcons();
  }
}

/**
 * Auto-dismiss alerts after 5 seconds
 */
function initAlerts() {
  const alerts = document.querySelectorAll('.alert-dismissible');
  alerts.forEach(alert => {
    setTimeout(() => {
      alert.classList.add('fade');
      setTimeout(() => alert.remove(), 300);
    }, 5000);
  });
}

/**
 * Helper to get Cookie value by name
 */
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

/**
 * Real-time exam countdown timer utility
 */
function initExamTimers() {
  const timerDisplay = document.getElementById('exam-countdown-timer');
  if (!timerDisplay) return;

  let remainingSeconds = parseInt(timerDisplay.dataset.secondsLeft, 10);
  if (isNaN(remainingSeconds) || remainingSeconds <= 0) return;

  const timerInterval = setInterval(() => {
    remainingSeconds--;

    if (remainingSeconds <= 0) {
      clearInterval(timerInterval);
      timerDisplay.textContent = '00:00';
      alert('समय समाप्त भयो! Time is up! Submitting exam...');
      const examForm = document.getElementById('exam-submission-form');
      if (examForm) examForm.submit();
      return;
    }

    const minutes = Math.floor(remainingSeconds / 60);
    const seconds = remainingSeconds % 60;
    timerDisplay.textContent = `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;

    if (remainingSeconds < 300) {
      timerDisplay.classList.add('text-danger', 'fw-bold');
    }
  }, 1000);
}
