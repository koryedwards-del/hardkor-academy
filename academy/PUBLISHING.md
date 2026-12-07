# Publishing Academy video lessons

1. Copy article-template.txt to academy/<lesson-slug>/index.html. Replace every placeholder with the actual lesson title, description, category, date, thumbnail, video URL and transcript. Use an HTTPS video URL serving MP4, or a site-relative MP4 path. For an external video provider, replace the video element with its supported accessible embed. Use a caption track if available.
2. Add the following card to the lesson-grid in academy/index.html, newest first. Replace all placeholders.

```html
<article class="lesson-card">
  <a href="/academy/LESSON-SLUG/">
    <div class="lesson-media"><img src="THUMBNAIL URL" alt="" loading="lazy"><span class="play-mark">▶ Watch</span></div>
    <p class="lesson-meta">CATEGORY · DATE</p>
    <h3>LESSON TITLE</h3>
    <p>SHORT DESCRIPTION</p>
  </a>
</article>
```

3. Replace the initial academy-feature section with the featured lesson when ready:

```html
<section class="academy-feature" aria-labelledby="featured-heading">
  <a class="feature-media" href="/academy/LESSON-SLUG/"><img src="THUMBNAIL URL" alt="LESSON TITLE"><span class="play-mark">▶ Watch</span></a>
  <div class="feature-copy"><p class="eyebrow">Featured lesson · CATEGORY</p><h2 id="featured-heading"><a href="/academy/LESSON-SLUG/">LESSON TITLE</a></h2><p>SHORT DESCRIPTION</p><p class="lesson-meta">DATE · Video and transcript</p></div>
</section>
```

4. Commit, deploy, verify video playback and transcript, then share the lesson URL on LinkedIn. Keep the video and transcript on the same lesson page. No new hosting provider is assumed.
