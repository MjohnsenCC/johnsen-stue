// Where things are: the repository, the game, and the work folder for pictures and half-finished files (not saved in git).
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
export const REPO = fileURLToPath(new URL('..', import.meta.url)), GAME = REPO + 'game/', WORK = path.resolve(process.env.WORK || REPO + 'work') + '/';
fs.mkdirSync(WORK, { recursive: true });
