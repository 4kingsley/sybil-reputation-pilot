# Publish this folder as a public Git repository

This package is a local Git repository with a tagged first-draft snapshot. It has no remote and is not public yet.

1. Sign in to your Git hosting account and create a **public empty repository**. Do not create another README or license there because this folder already has its own files.
2. From this folder in Terminal, connect the new repository and push the local branch and tag:

   ```sh
   git remote add origin https://github.com/YOUR-ACCOUNT/YOUR-REPOSITORY.git
   git push -u origin main
   git push origin v0.1-first-draft
   ```

3. Open the repository URL in a private/incognito browser window to confirm it is public and the data, code, and README can be viewed without signing in.
4. Send the instructor both the repository URL and the immutable tag link. If you make changes after review, create a new version tag instead of moving the existing tag.

Do not send a local filesystem path as the repository URL. After publishing, update the paper's “Code and data availability” sentence with the public URL and tag, then export the revised Word file.

