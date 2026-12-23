# Midnight in Busan

A personal travel journal for Emma, owned and hosted by Tom on GitHub. Migrated from Emma's original publicly accessible Wix site, with 54 original journal entries, their displayed publication dates and 698 unique locally stored image assets. All source images have been resized without cropping and converted to WebP; embedded photos retain their order. The website is generated from JSON files and requires only Python 3, with no third-party build dependencies.

## Before publishing
Review all posts and photographs together. Some original entries concern school, students and personal documents; delete or anonymise anything Emma does not want republished **before** creating the public repository. Hiding a post in the editor does not make its source or photos private. GitHub keeps commit history; don't commit anything private or sensitive.

## Publish (Tom, once)
1. Install GitHub Desktop from https://desktop.github.com/ and sign in to your own GitHub account.
2. Create a new local repository named `midnight-in-busan` with the default branch named `main`. Copy the CONTENTS of the supplied GitHub folder into the new repository, including hidden `.github`, `.pages.yml` and `.gitignore`.
3. Commit all the files to main with a message such as "Initial blog migration". Publish repository. For free GitHub Pages hosting, leave **Keep this code private** unchecked; confirm the repository belongs to your account, not an organisation or Emma.
4. On github.com, open the new repository → Settings → Pages → Build and deployment → Source → **GitHub Actions**. No extra workflow is needed.
5. Open Actions → Publish Midnight in Busan → Run workflow. Select main and run it. Wait for both jobs to finish successfully. Copy the page URL shown in Settings → Pages. An initial workflow that failed before enabling Pages can be rerun.
6. Open the real site, a post, its photos and /rss.xml. Don't delete the Wix site.

## Give only Emma access
1. From https://app.pagescms.org/ sign in with your GitHub account.
2. Install Pages CMS GitHub App, selecting **Only select repositories** and choosing only midnight-in-busan. Do not grant access to your teaching games and other repositories.
3. In Pages CMS, open midnight-in-busan. It will read the included .pages.yml configuration. Go to Collaborators → Invite collaborator → enter Emma's email address.
4. Emma accepts the invitation and signs in using the exact invited email address. She does not need a GitHub account or your password. Bookmark the editor link and the public blog URL.
5. Keep Emma as the sole invited collaborator, and do not add anyone else as a GitHub repository collaborator. Public visitors can read or copy the public content, but cannot change the repository. As the GitHub owner, Tom always retains ultimate access. The Pages CMS app is authorised to commit edits.
6. Check the editor as Emma. Create a non-sensitive test post, check the automatic deployment, and remove it when done. Verify private browser / signed-out visitors cannot open editor content.

## Emma's workflow
- Open Pages CMS, sign in, choose Midnight in Busan → Journal posts → New.
- Enter the title, pick a date, category and country/destination tags, write a short intro, upload a cover image and add a short description of it, then write the story in the visual editor. Use the image button to insert photos within the story. The editor accepts JPG, JPEG, PNG, WebP, GIF and AVIF; convert HEIC photos first, and aim for under 2 MB per image. The upload cap is 8 MB per file.
- Keep "Show on the blog" enabled and save. GitHub builds and publishes the updated site automatically, typically in a few minutes.
- To edit a post, choose it, make changes and save; the existing URL stays the same unless the file is renamed. To delete a post, remove it from Journal posts. Public copies or older Git history may remain.
- Blog details & socials lets you update your photo, banner, biography, social links and subscription URL. Empty social fields are hidden. Contact email is optional and will be publicly visible if entered.
- **Do not use the editor to store private drafts.** Write them in Notes, Word or another private document, then paste only when ready to publish.

## Email subscriptions
1. After the GitHub site is live, open its `rss.xml` address in a browser to check it.
2. Use https://follow.it/ to set up a feed from that RSS URL, on the free Basic plan (the free service may include advertising/branding).
3. If follow.it requests ownership verification, choose the **HTML file upload** claim method. Download the HTML verification file, then in your GitHub repository open the verification folder → Add file → Upload files. Commit that exact file without changing the name.
4. Once the deployment has finished, the file will be accessible at the public blog root. Return to follow.it and finish claiming the feed. Do not upload any password or API key.
5. In follow.it copy the feed's subscription / lean follow-page link (the latter normally ends in `?action=followPub`).
6. In Pages CMS → Blog details & socials, paste this into the follow.it subscription page URL field and save. The blog's Subscribe buttons will now open the actual signup page.
7. Subscribe using your own email and confirm. Publish a harmless test post to check a new-post notification arrives. Delivery timing depends on follow.it's polling and subscriber settings. Ask family to opt in again; the old Wix subscribers cannot safely be transferred automatically.

## Local preview and maintenance
The ZIP includes an offline Preview directory, using the same images as the GitHub folder. Open Preview/index.html after extracting the entire ZIP. The preview is not the online site; publishing, editor invitations and delivery of emails require the setup above.
For a regenerated preview, run `python build.py` in the GitHub repository and open dist/index.html. On GitHub, Actions builds this folder automatically. The dist folder is intentionally not committed.
The site supports responsive navigation, a dark/light theme, archive search, destination/year/category filters, an interactive destination map with automatically highlighted countries, a photo cover album with lightbox controls, article image galleries, links to share/copy posts, RSS, social profile links, and email signup once connected.

## Sources and migration notes
Original site: https://emmaesocolich.wixsite.com/midnightinbusan
Original titles, displayed dates and article bodies are preserved. The 54 pages listed in the public Wix blog posts sitemap were all recovered, ending January 13, 2025 (as displayed on the original website). No Taiwan entry was present in that sitemap. Cover and inline photos were downloaded locally and optimised; original Wix branding and interface were not copied. The new homepage is a destination map. The original Illinois-to-Busan map remains on About. Destination tags were assigned from the content of each article; the Taiwan tag refers to the Taipei layover described in “And so the Journey Begins”, not a separate Taiwan trip. Country tags can be edited in Pages CMS. Natural Earth 1:110m country geometries are used for the interactive map (https://www.naturalearthdata.com/downloads/110m-cultural-vectors/). The four categories and refreshed introductory bio are editorial organising choices, editable in Pages CMS. Some Wix-specific embeds, interactive elements, comments, likes, subscriber data and custom layouts cannot be transferred automatically.

Official help:
- https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- https://pagescms.org/docs/quick-start/
- https://pagescms.org/docs/guides/collaborators/
- https://follow.it/docs/publishers/getting-started/how-can-i-claim-my-feed-by-uploading-an-html-file
- https://follow.it/docs/publishers/getting-followers/what-is-the-lean-follow-page
