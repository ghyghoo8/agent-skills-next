"""Exercise a local asynchronous control in fresh Chromium contexts."""
from playwright.sync_api import sync_playwright, expect

PAGE = """<!doctype html><meta name="viewport" content="width=device-width">
<style>button:focus-visible {outline:3px solid navy}</style>
<button>Save</button><p role="status"></p>
<script>
const save = document.querySelector('button'), message = document.querySelector('p');
let calls = 0;
save.onclick = () => {
  if (save.getAttribute('aria-disabled') === 'true') return;
  save.setAttribute('aria-disabled', 'true');
  calls++;
  message.textContent = 'Saving';
};
function finish(ok) {
  message.textContent = ok ? 'Saved' : 'Failed. Try again.';
  save.setAttribute('aria-disabled', 'false');
}
</script>"""


def exercise(browser, width, guard):
    with browser.new_context(viewport={"width": width, "height": 600}) as ctx:
        page = ctx.new_page()
        page.set_content(PAGE if guard else PAGE.replace("if (save.getAttribute('aria-disabled') === 'true') return;", ""))
        button = page.get_by_role("button", name="Save")
        message = page.get_by_role("status")
        page.keyboard.press("Tab")
        expect(button).to_be_focused()
        if button.evaluate("b => getComputedStyle(b).outlineWidth") != "3px":
            raise AssertionError("focus indicator missing")
        page.keyboard.press("Enter")
        page.keyboard.press("Space")
        expect(message).to_have_text("Saving")
        count = page.evaluate("calls")
        if count != (1 if guard else 2):
            raise AssertionError(count)
        page.evaluate("finish(false)")
        expect(message).to_have_text("Failed. Try again.")
        expect(button).to_be_focused()
        expect(button).to_be_enabled()
        page.keyboard.press("Space")
        if page.evaluate("calls") != count + 1:
            raise AssertionError("retry missing")
        page.evaluate("finish(true)")
        expect(message).to_have_text("Saved")
        print(width, "guard", guard, "first submissions", count, "retry succeeded")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        print("Chromium", browser.version)
        for size in (360, 1280):
            for guarded in (False, True):
                exercise(browser, size, guarded)
        browser.close()
