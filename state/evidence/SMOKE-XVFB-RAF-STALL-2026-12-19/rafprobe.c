/* Minimal rAF probe: does WebKitGTK fire requestAnimationFrame under Xvfb?
 * Prints per-second samples: rAF count, setTimeout-chain count,
 * document.visibilityState, viewport size, hasFocus. Built against the
 * SYSTEM gtk3/webkit2gtk-4.1 (no LTS code involved). */
#include <gtk/gtk.h>
#include <webkit2/webkit2.h>
#include <jsc/jsc.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static WebKitWebView *webview;
static int samples = 0;
static int prev_raf = 0, prev_timers = 0;

static const char *HTML =
    "<html><body><script>"
    "window.rafCount=0;window.timerCount=0;"
    "function rafTick(){window.rafCount++;requestAnimationFrame(rafTick);}"
    "requestAnimationFrame(rafTick);"
    "function timerTick(){window.timerCount++;setTimeout(timerTick,0);}"
    "setTimeout(timerTick,0);"
    "</script></body></html>";

static void on_eval(GObject *obj, GAsyncResult *res, gpointer user_data) {
    (void)user_data;
    GError *err = NULL;
    JSCValue *value = webkit_web_view_evaluate_javascript_finish((WebKitWebView *)obj, res, &err);
    gchar *json = value ? jsc_value_to_string(value) : NULL;
    if (value) g_object_unref(value);
    if (json) {
        int raf = 0, timers = 0;
        /* crude field extraction; the payload shape is fixed */
        const char *p;
        if ((p = strstr(json, "\"raf\":"))) raf = atoi(p + 5);
        if ((p = strstr(json, "\"timers\":"))) timers = atoi(p + 9);
        g_print("t+%ds raf=%d (+%d/s) timers=%d (+%d/s) %s\n",
                samples + 1, raf, raf - prev_raf, timers, timers - prev_timers, json);
        prev_raf = raf;
        prev_timers = timers;
        g_free(json);
    } else if (err) {
        g_print("eval error: %s\n", err->message);
        g_error_free(err);
    }
    if (++samples >= 7) gtk_main_quit();
}

static gboolean poll(gpointer data) {
    (void)data;
    webkit_web_view_evaluate_javascript(
        webview,
        "JSON.stringify({raf:window.rafCount,timers:window.timerCount,"
        "vis:document.visibilityState,w:innerWidth,h:innerHeight,"
        "focus:document.hasFocus()})",
        -1, NULL, NULL, NULL, on_eval, NULL);
    return G_SOURCE_CONTINUE;
}

int main(int argc, char **argv) {
    gtk_init(&argc, &argv);
    GtkWidget *win = gtk_window_new(GTK_WINDOW_TOPLEVEL);
    gtk_window_set_default_size(GTK_WINDOW(win), 800, 600);
    g_signal_connect(win, "destroy", G_CALLBACK(gtk_main_quit), NULL);
    webview = WEBKIT_WEB_VIEW(webkit_web_view_new());
    gtk_container_add(GTK_CONTAINER(win), GTK_WIDGET(webview));
    webkit_web_view_load_html(webview, HTML, NULL);
    g_timeout_add_seconds(1, poll, NULL);
    gtk_widget_show_all(win);
    gtk_main();
    return 0;
}