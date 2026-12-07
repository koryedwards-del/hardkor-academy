document.querySelectorAll('.lesson-grid .lesson-card > a:first-child').forEach(link => {
  const media = link.querySelector('.lesson-media');
  if (!media) return;
  const copy = document.createElement('div');
  copy.className = 'topic-copy';
  Array.from(link.childNodes).filter(node => node !== media).forEach(node => copy.append(node));
  const action = document.createElement('span');
  action.className = 'topic-action';
  action.textContent = 'Watch or read more →';
  copy.append(action);
  link.prepend(copy);
  const mark = media.querySelector('.play-mark');
  if (mark) mark.remove();
});