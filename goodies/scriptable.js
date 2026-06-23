const URL = "https://example.org/mailcheck.json";
const STALE_HOURS = 24;

function parseDate(s) {
    const [datePart, timePart] = s.split(" ");

    const [y, m, d] = datePart.split("-").map(Number);
    const [hh, mm, ss] = timePart.split(":").map(Number);

    return new Date(y, m - 1, d, hh, mm, ss);
}

function shortAge(date) {
    const diff = Math.floor((Date.now() - date.getTime()) / 1000);

    const days = Math.floor(diff / 86400);
    if (days > 0) return `${days}d`;

    const hours = Math.floor(diff / 3600);
    if (hours > 0) return `${hours}h`;

    const mins = Math.floor(diff / 60);
    return `${mins}m`;
}

const widget = new ListWidget();
widget.setPadding(16, 16, 16, 16);
widget.url = URL;

try {
    const data = await new Request(URL).loadJSON();

    const checkDate = parseDate(data["last-check"]);
    const uptimeDate = parseDate(data["uptime"]);

    const ageHours =
        (Date.now() - checkDate.getTime()) / 3600000;

    let bgColor;
    let status;

    if (String(data.mail).toLowerCase() !== "ok") {
        bgColor = new Color("#C62828");
        status = "✗ FAIL";
    } else if (ageHours > STALE_HOURS) {
        bgColor = new Color("#EF6C00");
        status = "⚠ STALE";
    } else {
        bgColor = new Color("#2E7D32");
        status = "✓ OK";
    }

    widget.backgroundColor = bgColor;

    const title = widget.addText("MailCheck");
    title.font = Font.boldSystemFont(18);
    title.textColor = Color.white();
    title.centerAlignText();

    widget.addSpacer(12);

    const state = widget.addText(status);
    state.font = Font.boldSystemFont(26);
    state.textColor = Color.white();
    state.centerAlignText();

    widget.addSpacer();

    const check = widget.addText(
        `${shortAge(checkDate)} ago`
    );
    check.font = Font.systemFont(14);
    check.textColor = Color.white();
    check.centerAlignText();

    widget.addSpacer(4);

    const uptime = widget.addText(
        `up since ${shortAge(uptimeDate)}`
    );
    uptime.font = Font.systemFont(14);
    uptime.textColor = Color.white();
    uptime.centerAlignText();
} catch (e) {
    console.log(e);

    widget.backgroundColor = new Color("#455A64");

    const title = widget.addText("MailCheck");
    title.font = Font.boldSystemFont(18);
    title.textColor = Color.white();
    title.centerAlignText();

    widget.addSpacer(12);

    const state = widget.addText("⚠ ERROR");
    state.font = Font.boldSystemFont(24);
    state.textColor = Color.white();
    state.centerAlignText();

    widget.addSpacer();

    const msg = widget.addText("Cannot fetch data");
    msg.font = Font.systemFont(12);
    msg.textColor = Color.white();
    msg.centerAlignText();
}

if (!config.runsInWidget) {
    await widget.presentSmall();
}

Script.setWidget(widget);
Script.complete();
