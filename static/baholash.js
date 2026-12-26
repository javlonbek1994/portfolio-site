/* Talaba javoblari shu brauzerda saqlanadi. */
var BH = {
  get: function (k) { try { return JSON.parse(localStorage.getItem('muzeylab.' + k)) || {}; } catch (e) { return {}; } },
  set: function (k, v) { try { localStorage.setItem('muzeylab.' + k, JSON.stringify(v)); return true; } catch (e) { return false; } }
};
