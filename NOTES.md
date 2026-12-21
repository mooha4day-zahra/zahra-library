# Repo notes

## Pushing large book files from a sparse clone

A `--filter=blob:none` clone with a sparse checkout keeps paths outside the
sparse set marked skip-worktree. Copying a new PDF into `books/` and running
`git add` then commits nothing for that path, and the push reports success
while the old blob stays on the server. It happened once with `books/b52.pdf`.

To replace a book file:

    git sparse-checkout add /books      # fetch the existing books once
    git update-index --no-skip-worktree books/b52.pdf
    cp new.pdf books/b52.pdf
    git add -f books/b52.pdf

Always verify the result by size, never by the push exit code:

    curl -s https://raw.githubusercontent.com/mooha4day-zahra/zahra-library/main/books/b52.pdf -o /tmp/x.pdf
    stat -c%s /tmp/x.pdf

Then confirm the published copy after the Pages build finishes, since Pages
serves from its own build of the commit.
