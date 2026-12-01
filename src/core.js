
'use strict';

const Core = (() => {
    const states = {
        MENU: ['CHARACTER_SELECTION', 'RUNNING', 'QUESTION', 'FINAL_CINEMATIC'],
        CHARACTER_SELECTION: ['MENU', 'RUNNING'],
        RUNNING: ['BOSS_INTRO', 'PAUSED', 'GAME_OVER', 'MENU'],
        BOSS_INTRO: ['QUESTION', 'PAUSED', 'MENU'],
        QUESTION: ['BOSS_DEFEATED', 'PAUSED', 'MENU'],
        BOSS_DEFEATED: ['TRANSITION', 'FINAL_CINEMATIC', 'PAUSED', 'MENU'],
        TRANSITION: ['RUNNING', 'PAUSED', 'MENU'],
        PAUSED: ['RUNNING', 'BOSS_INTRO', 'QUESTION', 'BOSS_DEFEATED', 'TRANSITION', 'FINAL_CINEMATIC', 'MENU'],
        GAME_OVER: ['RUNNING', 'MENU'],
        FINAL_CINEMATIC: ['COMPLETED', 'PAUSED', 'MENU'],
        COMPLETED: ['MENU', 'RUNNING']
    };

    const BOSS_COUNT = 8;
    const MAX_LIVES = 10;
    const BOSS_INTERVAL = 20;

    function configured(q) {
        return !!q &&
            Array.isArray(q.options) &&
            Array.isArray(q.correct) &&
            q.correct.length > 0 &&
            q.correct.every(a =>
                typeof a === 'string' &&
                /^[ABC]$/.test(a) &&
                a.charCodeAt(0) - 65 < q.options.length
            );
    }

    function valid(q, s) {
        return configured(q) && q.correct.includes(s);
    }

    function fresh(character = 'chica') {
        return {
            character,
            boss: 0,
            elapsed: 0,
            lives: MAX_LIVES,
            hearts: 0,
            gold: 0,
            distance: 0,
            total: 0,
            status: 'RUNNING'
        };
    }

    function tick(p, dt) {
        if (p.status !== 'RUNNING') return false;

        dt = Math.max(0, Math.min(dt, BOSS_INTERVAL - p.elapsed));

        p.elapsed += dt;
        p.total += dt;
        p.distance += dt * 12;

        if (p.elapsed >= BOSS_INTERVAL - 1e-8) {
            p.elapsed = BOSS_INTERVAL;
            p.total = (p.boss + 1) * BOSS_INTERVAL;
            p.distance = p.total * 12;
            p.status = 'BOSS_INTRO';
            return true;
        }

        return false;
    }

    function defeat(p) {
        if (p.status !== 'QUESTION') return false;

        p.boss++;
        p.elapsed = 0;
        p.total = p.boss * BOSS_INTERVAL;

        p.status = p.boss === BOSS_COUNT
            ? 'FINAL_CINEMATIC'
            : 'TRANSITION';

        return true;
    }

    return {
        states,
        BOSS_COUNT,
        MAX_LIVES,
        BOSS_INTERVAL,
        configured,
        valid,
        fresh,
        tick,
        defeat
    };
})();

if (typeof module !== 'undefined') module.exports = Core;