/* oeneyeOS Console: simulated prices, Print key snapshot, firmware info */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <conio.h>
#include <time.h>

static char screen[4096];
static size_t used;
static char status[512] = "Ready.";
static char bios[512] = "Firmware information not available.";

static void line(const char *fmt, ...)
{
    char text[600];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(text, sizeof text, fmt, ap);
    va_end(ap);
    int n = snprintf(screen + used, sizeof screen - used, "%-78.78s\n", text);
    if (n > 0 && used + n < sizeof screen) used += n;
}

/* n-th string (1-based) in the text area after an SMBIOS structure */
static const char *smstr(const BYTE *p, const BYTE *end, int n)
{
    const char *s = (const char *)p + p[1];
    if (n == 0) return "-";
    while (s < (const char *)end && *s) {
        if (--n == 0) return s;
        s += strlen(s) + 1;
    }
    return "-";
}

static void read_firmware(void)
{
    UINT size = GetSystemFirmwareTable('RSMB', 0, NULL, 0);
    if (size < 8) return;
    BYTE *buf = calloc(size + 2, 1);
    if (!buf) return;
    if (GetSystemFirmwareTable('RSMB', 0, buf, size) == size) {
        const BYTE *p = buf + 8, *end = buf + size;
        int len = 0;
        bios[0] = 0;
        while (p + 4 <= end && p[1] >= 4 && p + p[1] <= end && p[0] != 127) {
            if (p[0] == 0 && p[1] > 8)
                len += snprintf(bios + len, sizeof bios - len,
                    "BIOS:   %.30s %.20s (%.10s)\n", smstr(p, end, p[4]),
                    smstr(p, end, p[5]), smstr(p, end, p[8]));
            else if (p[0] == 1 && p[1] > 5)
                len += snprintf(bios + len, sizeof bios - len,
                    "System: %.30s %.30s\n", smstr(p, end, p[4]),
                    smstr(p, end, p[5]));
            if (len >= (int)sizeof bios) break;
            const BYTE *q = p + p[1];
            while (q + 1 < end && (q[0] || q[1])) q++;
            p = q + 2;
        }
    }
    free(buf);
}

static void save_screen(void)
{
    const wchar_t *home = _wgetenv(L"USERPROFILE");
    wchar_t path[MAX_PATH];
    SYSTEMTIME t;
    GetLocalTime(&t);
    _snwprintf(path, MAX_PATH - 1, L"%ls\\oeneyeos_%04d%02d%02d_%02d%02d%02d.txt",
               home ? home : L".", t.wYear, t.wMonth, t.wDay,
               t.wHour, t.wMinute, t.wSecond);
    path[MAX_PATH - 1] = 0;
    FILE *f = _wfopen(path, L"w");
    int ok = f && fputs(screen, f) >= 0;
    if (f && fclose(f) != 0) ok = 0;
    snprintf(status, sizeof status, ok ?
        "Saved to your user folder at %02d:%02d:%02d." :
        "Could not save (%02d:%02d:%02d).", t.wHour, t.wMinute, t.wSecond);
}

int main(void)
{
    const char *sym[] = { "DEMO-PWR", "DEMO-GAS", "DEMO-OIL", "DEMO-CO2" };
    double price[] = { 92.50, 34.10, 71.80, 66.40 }, change[4] = { 0 };
    HANDLE out = GetStdHandle(STD_OUTPUT_HANDLE);
    COORD home = { 0, 0 };
    BOOL hotkey = RegisterHotKey(NULL, 1, 0, VK_SNAPSHOT);
    ULONGLONG next = 0;

    SetConsoleTitleA("oeneyeOS Console");
    srand((unsigned)time(NULL));
    read_firmware();
    system("cls");

    for (;;) {
        MSG msg;
        while (PeekMessage(&msg, NULL, 0, 0, PM_REMOVE))
            if (msg.message == WM_HOTKEY) { save_screen(); next = 0; }
        while (_kbhit()) {
            int c = _getch();
            if (c == 'q' || c == 'Q') {
                if (hotkey) UnregisterHotKey(NULL, 1);
                return 0;
            }
            if (c == 's' || c == 'S') { save_screen(); next = 0; }
        }
        if (GetTickCount64() >= next) {
            if (next) for (int i = 0; i < 4; i++) {
                change[i] = (rand() % 101 - 50) / 100.0;
                price[i] += change[i];
                if (price[i] < 1) price[i] = 1;
            }
            next = GetTickCount64() + 1000;
            used = 0;
            line("oeneyeOS Console - SIMULATED PRICES, NO REAL TRADING");
            line("");
            line("%-12s %10s %10s", "SYMBOL", "PRICE", "CHANGE");
            for (int i = 0; i < 4; i++)
                line("%-12s %10.2f %+10.2f", sym[i], price[i], change[i]);
            line("");
            char copy[sizeof bios];
            strcpy(copy, bios);
            for (char *s = strtok(copy, "\n"); s; s = strtok(NULL, "\n"))
                line("%s", s);
            line("");
            line(hotkey ? "[Print] or [S] save screen   [Q] quit"
                        : "Print key is in use. [S] save screen   [Q] quit");
            line("%s", status);
            SetConsoleCursorPosition(out, home);
            fputs(screen, stdout);
            fflush(stdout);
        }
        Sleep(30);
    }
}
