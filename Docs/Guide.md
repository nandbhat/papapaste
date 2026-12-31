# Using PapaPaste

[Download and install](../README.md#get-started) · [Search](#find-and-quick-paste) · [Paste Stack](#paste-stack) · [Direct Paste](#direct-paste) · [Privacy](#privacy-and-retention)

On a fresh installation, choose whether to save encrypted history and click **Get Started** to begin capture. Direct Paste is optional. It requires Accessibility permission, which lets PapaPaste control apps and monitor keyboard input. You can skip it and paste manually.

Copy text after launch. Click the PapaPaste icon in the menu bar to see up to ten recent clips. Choose a preview to copy the original clip again. Use ⌘V in the destination app. The menu also lets you pause capture, clear history or quit.

Choose **What’s New…** in the PapaPaste menu to read about this and previous versions. These [release notes](../CHANGELOG.md) work offline in the app.

## Updates

If you have Beta 5 or earlier, install [the latest DMG](../README.md#get-started) once. Run PapaPaste from Applications.

From Beta 6 onward, open the PapaPaste menu and choose **Check for Updates…**. To check automatically, accept the prompt or turn on **Check GitHub daily for updates** in **What’s New…**. Turn it off there any time. When a new beta is available, the menu bar icon changes to a down arrow. Choose **Update Available…** to read what changed and decide when to install.

Updating restarts the app. Finish your Paste Stack and save any clips you need from a memory-only session first. Encrypted history stays on your Mac. macOS may ask you to approve Accessibility or Keychain access again.

## Upgrading from psst or CocoPaste

Save any clips you want to keep from a memory-only session, then quit psst or CocoPaste. Drag PapaPaste into Applications and open it. Check your saved clips and settings before removing the previous app. Keep the original Application Support folder and Keychain entry in place.

You may be asked to approve Keychain access again. If Direct Paste stops working, follow the [Accessibility setup](#direct-paste) for PapaPaste. Avoid running both apps together.

## Clipboard panel

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="history-dark.png">
  <img src="history-light.png" width="1026" alt="PapaPaste clipboard history showing a sunset image, ferry details, a trail map link and a saved postcard.">
</picture>

Press ⇧⌘V or choose Open History in the menu. The panel appears at the bottom of the display under the pointer. Its cards show a snapshot of the history when opened. The app label is estimated from the frontmost app at capture time and can be wrong if you switch quickly.

- Scroll horizontally, click a card or use ← and → to select.
- Press Return or click **Paste** to paste the selection. Without Accessibility access, the button reads **Copy**. Double-click a card to paste that card alone. Drag a card into an app that accepts its format to copy it there.
- Escape closes a preview, clears a search, then dismisses the panel. ⇧⌘V closes it immediately.
- If another app owns the shortcut, Open History remains available in the menu.

## Pinboards, favorites and snippets

Use the tabs or the **+** menu in the panel header to open Favorites, Snippets or any pinboard. The menu includes all boards when space is limited. Search matches clip names and contents in the current view. Ordered selections stay intact when you switch views.

- Hover over a card or focus it with the arrow keys. Open its **…** menu to rename it, add it to Favorites or toggle its membership in one or more pinboards. ⌘D toggles the focused favorite. Renaming changes the label only. Leave the name empty to reset it.
- Choose **New Pinboard** in the **+** menu or **Pin to New Board** on a card. Open a board to rename or delete it. Deleting a board removes its memberships. Clips that lose their last pin immediately become subject to normal history limits and expiry.
- Press **⌘N** in the panel for a new plain-text snippet. Use the card menu to save a separate snippet from a text clip or edit an existing snippet. Press **⌘Return** to save or Escape to cancel. A saved copy is independent of the original, including when you later exclude its source app.
- Favorites, snippets and clips on any board are pinned. Renaming alone does not pin a clip. **Clear Unpinned History** leaves pins and board names intact. **Clear History Including Pins** asks for confirmation before removing everything, including empty boards and stack undo.
- **Memory-only mode applies to pins too.** Enable **Save encrypted history on this Mac** under History & Privacy to keep them after quit. Pinning never turns on disk storage automatically.

## Images, screenshots and files

- Copy a PNG, JPEG or TIFF image, or use ⌃⇧⌘4 to capture a region to the clipboard. Saving a screenshot to disk alone does not add it to history. Image clips keep the original image bytes.
- Copy files or folders in Finder. Each copy becomes a single card holding the local file URLs in order. A copied image file is a file reference. Moving, deleting or unmounting the original can make a reference unavailable. Deleting a card leaves the original untouched.
- Cards for single image files show thumbnails as they come into view, before you select them. macOS may ask for folder access when you browse images in protected locations. If PapaPaste can't read a file, the card still shows its name.
- Choose **… → Quick Look** in the panel header or press **⌘Y** to inspect the focused card. Files open in an embedded macOS Quick Look view. Use the file arrows for a grouped Finder copy. Images use an in-memory preview, and text and links show their local text. Press Escape to return to the cards.
- Choose **… → Type** to narrow results to text, rich text, links, images or files and folders. Combine it with the app filter and search. File cards match names. Image cards show dimensions.
- **Paste All** combines file-only clips into one Finder selection or text-based clips into a string. Multiple image clips and mixed media require **Start Stack**. Each stack step preserves the original format. A missing file leaves its entry in the stack for retry or Skip.
- Dragging a card offers that clip, including every reference in a grouped file card, as a copy. The destination decides which formats it accepts.

## Rich text and links

Press **Return** to paste one clip with its original RTF, HTML or web address when available. The receiving app chooses which format it accepts. Double-click, quick paste, menu copies and individual Paste Stack items preserve those formats too. **Shift+Return** sends only the plain text. Paste All combines multiple text clips as plain text with the newline separator.

PapaPaste recognizes HTTP and HTTPS links and searches both the display text and the URL. Cards show text and the address when they differ. PapaPaste never renders HTML or downloads previews. A receiving app may load remote content when it accepts HTML. Shift+Return strips that markup from the outgoing clipboard without altering the saved clip.

## Find and quick paste

Open ⇧⌘V and start typing, or press ⌘F to select the search field. Search runs locally across the full text of each clip, including text beyond the card preview. Choose **… → Source app** to narrow the matches. Unknown app lists clips without an app label. Active filters appear next to Search. Choose **Clear filters** inside that menu to keep your search text.

- Tab switches between search and the cards. While typing, ↓ or ↑ moves to the next or previous match. Use ← and → on cards and Space to mark a card. With nothing marked, ↑ and ↓ also navigate results. Escape clears the query and preserves filters.
- Press ⌘1 through ⌘9 to paste just the corresponding result. The shortcut labels at the bottom of the first nine cards follow the filtered results. Without Accessibility permission, quick paste copies the result for manual pasting.
- Numbered badges at the bottom-right show the paste order. Filtering keeps marked clips selected even when they are hidden. Return pastes the marked selection if compatible. Otherwise it pastes the focused match when nothing is marked.
- Filters reset when you reopen the panel.

## Choose the paste order

Hover over a card and click **+**, ⌘-click it, or use ← and → and press Space to mark it. Clips are numbered in the order you mark them. The number appears at the bottom-right of each card. The outline shows keyboard focus.

- Shift-click adds a range from the last toggled card, or from the cursor if there is no anchor.
- Toggle a numbered card off to remove it and close the gap. Toggle it on again to append it.
- Click a card without modifiers to return to a single selection. Closing the panel resets the selection.

The compact panel does not show an order list or combined preview. To change the order, unmark clips and mark them again in the desired order.

## Paste All

Mark two or more compatible clips, then press Return or click **Paste All**. Text-based clips are combined as plain text with newlines between them. A files-only selection is combined into one Finder selection. Multiple images and mixed types cannot be combined. Use Start Stack to paste them one at a time.

Without Accessibility access, **Copy All** places the combined result on the clipboard for manual pasting.

## Paste Stack

Paste several clips in order without switching back to the app you copied them from. The small indicator shows how many clips are ready. Your clips stay hidden until you expand it.

- **From history** — Open ⇧⌘V, mark clips and arrange them in paste order. After marking at least one clip, choose **Start Stack** from the **…** menu or press ⇧⌘C. Each clip stays separate regardless of the Paste All separator.
- **From new copies** — Press ⇧⌘C with no clips marked, or choose Collect Paste Stack from the menu. Copy items in the order you need them. An exact repeat keeps its first position in the stack. Plain and formatted versions stay separate. The first paste or Copy Next stops collection.

With Direct Paste enabled, wait for **⌘V to paste next**. Press ⌘V in each field. For example, after copying a name and an email, press ⌘V, Tab, then ⌘V. If you see **Copy Next** instead, click it before each ⌘V. Copy Next advances immediately.

### Manage a running stack

Click the down arrow to see the remaining clips and controls. Click the up arrow to hide them again.

- Drag a row to change the order.
- Double-click the text in any row or click its action button to paste that item out of turn. In manual mode this copies the item. The rest stay in order.
- Skip removes the next row without changing the clipboard.
- Paste All sends the remaining rows together. Copy All does the same for manual pasting. For text rows, Paste All uses newlines.
- Undo restores the queue before the last move, skip, paste or manual copy. It leaves the clipboard and destination document alone. Copies collected after a move or skip are preserved. Undo does not restart collection after delivery.

The indicator disappears after the last clip. Choose **Undo Last Stack Change** from the PapaPaste menu to restore it. PapaPaste keeps one undo snapshot in memory until you undo, start a new stack, cancel, clear history or quit.

Press ⇧⌘C again or click × to cancel. Completion and cancellation release the temporary ⌘V shortcut and leave the system clipboard as it is. Opening history temporarily suspends the shortcut. Copying a menu preview switches a running stack to manual mode. Clear History cancels the stack and discards its undo snapshot.

Automatic mode advances when PapaPaste sends the paste keystroke. An app can ignore it or read the clipboard late. Check the destination before advancing quickly.

## Direct paste

To enable direct paste, choose **Open Accessibility Settings for Direct Paste…** from the PapaPaste menu. In System Settings → Privacy & Security → Accessibility, add PapaPaste if needed and turn it on. Local builds are ad hoc signed, so macOS may require approval again after a rebuild. If the switch remains on but direct paste is unavailable after a rebuild, quit PapaPaste, remove its stale Accessibility entry, add the current copy of PapaPaste from Applications or your build folder, enable it, and restart PapaPaste.

Without access, PapaPaste copies the selected content, closes the panel and shows a reminder to press ⌘V. Menu bar previews always copy only.

With access, PapaPaste places the selection on the system clipboard, closes the panel and sends ⌘V to the app that was in front when the panel opened. It checks the clipboard revision and frontmost app again before sending. When the target exposes a focused Accessibility element or window, PapaPaste also checks that it still matches. A focus change falls back to manual paste. Some apps expose only the window or process. PapaPaste cannot confirm that the recipient accepted the shortcut. The selected content stays on the clipboard. Using a single clip moves it to the front of history without changing its original copy time. Pasting a stack advances the queue in the order you chose.

## Privacy and retention

Choose **History & Privacy…** in the menu bar, make changes and click **Apply changes**. The default limits allow up to 100 unpinned clips, 25 MiB of clipboard content and no automatic expiry. Preferences, including excluded app names and bundle identifiers, persist separately from clipboard contents.

- Choose 10–500 unpinned clips and 1–100 MiB. Pinned clips count toward the shared byte limit. If they fill it, PapaPaste skips new copies until space is available. The byte limit includes UTF-8 text, URLs, RTF, HTML, image data and file references. Referenced file contents are never stored by PapaPaste. It excludes metadata, database overhead and the separate stack. Identical words with different formats are separate clips. If a clip exceeds the limit, pins leave too little space or a selection has an unsupported format, a brief notice explains the skip without displaying the clip.
- For unpinned clips, set expiration to 15 minutes, 1 hour, 1 day, 7 days or 30 days. Age starts at the latest copy. Expiration runs even while capture is paused. If PapaPaste is closed, saved clips are checked on next launch.
- **Ignored Apps → Choose apps…** excludes apps by bundle identifier. Applying purges their attributed clips. PapaPaste checks the frontmost app before reading text. Fast app changes and unidentifiable sources can defeat attribution. Pause capture before copying sensitive text.
- Choose Delete from History in the … menu or press ⌘⌫ on a focused card to delete a clip, including its pins. Delete alone removes it from the ordered selection. Deleted, excluded and expired clips also leave search, previews, the running stack and its undo snapshot. Both history clearing actions also clear the stack. The macOS clipboard stays unchanged.

**Save encrypted history on this Mac** stores clips in `~/Library/Application Support/psst/history.sqlite`. PapaPaste uses CryptoKit AES-256-GCM for each clip and the board list. Clipboard data, file paths, source labels, timestamps, favorites and snippets are encrypted. SQLite structure, random record IDs, record counts and approximate sizes remain visible. The random key lives in the macOS login Keychain. Losing that key makes saved history unreadable. A locally signed update may prompt for Keychain access again.

Upgrading from Beta 1 keeps your saving preference. On first successful open, PapaPaste converts the old database in a single transaction. Quit older versions before upgrading and avoid reopening them after migration. An unavailable key or invalid record leaves the previous database in place, which means a failed migration can leave unencrypted history on disk. Check **History & Privacy**, unlock the Keychain and retry with saving enabled. Switching saving off after a successful open deletes the database and keeps current clips in memory. The Keychain item remains available for future use.

Encryption protects a copy of the saved data. Clips remain readable in the open app and in process memory. The macOS clipboard, original files, old backups and filesystem snapshots are outside this protection.

## Limitations

PapaPaste checks the clipboard every 75 ms when idle. While collecting a stack and for 1.5 seconds after each captured copy, it checks every 30 ms. Opening history checks immediately. Copies overwritten between checks can still be missed. For a rapid sequence, start collecting with ⇧⌘C before the first copy. Grouped copies must consist entirely of file URLs. Other multi-item copies are skipped. HTML alone requires a plain text version, HTTP(S) address or readable RTF.

PapaPaste ignores standard concealed, transient and autogenerated markers. Unmarked sensitive text can still appear in the menu. Pause before copying secrets. Clipboard features work offline. Manual checks and optional daily checks contact GitHub for a signed update feed. GitHub sees your IP address and the app’s request details. Your clips and clipboard settings stay on your Mac. macOS Universal Clipboard operates independently.
