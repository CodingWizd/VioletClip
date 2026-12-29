# VioletClip

VioletClip has a Windows 11 clipboard drawer and a Base44 web companion. The web interface is adapted from the multi-device page supplied in the Violet Midnight bundle. Your clipboard history stays on your device unless you choose to share selected items.

## Try the web companion

[Open the Base44 editor preview](https://app.base44.com/apps/6b33d028bd25307dffcb126f/editor/preview). Choose **Quick Send**, type a short note, choose **School** and save. Open **Clipboard Shelf** and filter by School. Press **2** to try snippets or **4** to see the transfer options.

The web app stores a local shelf for each account in the browser. Signing in opens a separate shelf. To move guest clips to your account, export them as JSON and import them after signing in. The account backup is manual and each save replaces the previous backup. Merge adds saved items to this browser. Don't use a shared browser for private notes.

## Run the Windows app

Open `desktop/Launch-VioletClip.cmd` with Python 3 installed on Windows 11. The launcher installs PySide6 if needed. See [Windows controls](desktop/README.md). Automatic startup is optional. Leave cloud settings blank to use local mode.

## Source layout

- `src/routes/index.jsx` mounts the shelf. `src/lib/violet-shelf.js` and `src/lib/violet-style.css` contain its markup, interactions and colors.
- `src/lib/violet-backup.js` and `base44/entities/VioletClipBackup.jsonc` implement signed-in web backups. Direct record access is scoped to the creator.
- `desktop/` includes the Windows source, icons and launchers. The connector maps pinned entries to the actual desktop SQLite schema.
- `optional-sync/` holds the separately deployable single-owner sync function and schema. This endpoint is independent of web account backups. It is not enabled in the preview. It requires a server-side VIOLETCLIP_SYNC_KEY. Anyone with that key can read or update the shared snapshot. The desktop client stores configured credentials in plain text in its own user profile.
- `tests/` exercises the Windows SQLite schema and the optional sync function. The server tests use simulated storage.

No clipboard database, credentials or real user snapshots belong in this source repository. Files, images, unpinned Windows clips and Private Vault entries are excluded from desktop exports. Pinned text and snippets can still contain sensitive information. Keep the optional GitHub data sync separate from source control.

## Development

Run `npm ci`, then `npm run dev` for the web UI. Use a linked Base44 development environment for account features. Run `npm run lint` and `npm run build` before packaging. Check the target app before deploying. The preview and this source snapshot are independent unless GitHub synchronization is explicitly connected.

Run `node --test tests/sync.test.mjs` and, after installing `desktop/requirements.txt`, `python tests/test_sync.py`. Windows-specific hotkeys and device sync need a Windows machine and a configured endpoint.
