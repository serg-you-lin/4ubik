/** web/js/skin.js - backgrounds and gradient text made with xeerpe. */
import { Builder } from 'xeerpe';
import { CELLS } from './engine.js';

const color = (id) => CELLS.find((cell) => cell.id === id).color;

/** The title runs through the colours of the cells. */
export function paintTitle(element) {
  const ids = ['D', 'L', 'R', 'A', 'B'];
  const style = new Builder()
    .linearGradient({
      angle: '100deg',
      colors: ids.map((id, i) => ({ color: color(id), position: `${i * 25}%` })),
    })
    .toTextStyle();
  Object.assign(element.style, style);
}

/** A slow aurora in the colours of the cells, dark enough for white text. */
export function paintWin(element, calm) {
  const blob = (id, position) => ({
    position, from: `${color(id)}8c`, to: 'transparent', colorToPosition: '55%',
  });
  const builder = new Builder()
    .meshGradient({
      background: '#0b0d18',
      layers: [blob('A', '10% 15%'), blob('B', '90% 10%'), blob('R', '95% 95%'), blob('F', '5% 100%')],
    })
    .grain({ intensity: 2 });
  if (!calm) builder.aurora({ duration: '7s' });
  Object.assign(element.style, builder.toStyle());
}
