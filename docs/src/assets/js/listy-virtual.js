window.dash_clientside = window.dash_clientside || {};
window.dash_clientside.docs = window.dash_clientside.docs || {};

window.dash_clientside.docs.populateVirtualListy = function(id) {
    if (!id) return window.dash_clientside.no_update;
    return Array.from({length: 10000}, (_, index) => ({id: index, children: `Virtual item ${index}`}));
};
