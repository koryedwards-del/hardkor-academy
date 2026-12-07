document.querySelectorAll('.lesson-grid .lesson-card').forEach(async card => {
  const link = card.querySelector('a[href]');
  if (!link) return;
  const section = document.createElement('section');
  section.className = 'library-transcript';
  const heading = document.createElement('h4');
  heading.textContent = 'Transcript';
  section.append(heading);
  card.append(section);
  try {
    const response = await fetch(link.href, {cache:'no-cache'});
    if (!response.ok) throw new Error('Transcript unavailable');
    const doc = new DOMParser().parseFromString(await response.text(), 'text/html');
    const source = doc.querySelector('.transcript');
    if (!source) throw new Error('Transcript unavailable');
    const paragraphs = source.querySelectorAll('p');
    if (!paragraphs.length) throw new Error('Transcript unavailable');
    paragraphs.forEach(p => { const copy = document.createElement('p'); copy.textContent = p.textContent; section.append(copy); });
  } catch {
    const fallback = document.createElement('a');
    fallback.href = link.href;
    fallback.textContent = 'Read transcript on the training tip page';
    section.append(fallback);
  }
});