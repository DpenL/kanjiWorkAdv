// Tiny in-script event bus, so the practice guide can notice clicks on other features.
type Handler = () => void;
const handlers: Record<string, Handler[]> = {};

export function on(event: string, fn: Handler): void {
    (handlers[event] = handlers[event] || []).push(fn);
}

export function emit(event: string): void {
    for (const fn of handlers[event] || []) {
        try {
            fn();
        } catch (e) {
            console.warn("[kc] handler failed", event, e);
        }
    }
}
