// Управление: клавиатура и свайпы.

const KEYS = {
  ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right',
  ArrowUp: 'up', KeyW: 'up', Space: 'up', ArrowDown: 'down', KeyS: 'down',
  KeyP: 'pause', Escape: 'pause',
};

export function listen(surface, act) {
  addEventListener('keydown', (event) => {
    const action = KEYS[event.code];
    if (!action || event.repeat || event.ctrlKey || event.metaKey || event.altKey) return;
    if (event.target.closest?.('input')) return;
    if (act(action)) event.preventDefault();
  });

  let start = null;
  const reach = () => Math.max(22, Math.min(innerWidth, innerHeight) * 0.06);
  surface.addEventListener('pointerdown', (event) => {
    if (start) return;
    start = { id: event.pointerId, x: event.clientX, y: event.clientY };
    surface.setPointerCapture?.(event.pointerId);
  });
  surface.addEventListener('pointermove', (event) => {
    if (!start || event.pointerId !== start.id) return;
    const dx = event.clientX - start.x, dy = event.clientY - start.y;
    if (Math.max(Math.abs(dx), Math.abs(dy)) < reach()) return;
    act(Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'right' : 'left') : dy > 0 ? 'down' : 'up');
    // палец можно не отрывать: следующий свайп считается от этой точки
    start.x = event.clientX;
    start.y = event.clientY;
  });
  const end = (event) => {
    if (start?.id === event.pointerId) start = null;
  };
  surface.addEventListener('pointerup', end);
  surface.addEventListener('pointercancel', end);
}
