window.dash_clientside = window.dash_clientside || {};
window.dash_clientside.docs = window.dash_clientside.docs || {};

window.dash_clientside.docs.updateVirtualTableData = function(count, empty, preferences) {
    const length = empty ? 0 : Math.max(0, Math.min(10000, Number(count) || 0));
    const english = preferences && preferences.locale === 'en-us';
    const rows = Array.from({length}, (_, index) => ({
        id: index,
        firstName: `小明 ${index.toString(16)}`,
        lastName: '王',
        age: 25 + index % 10,
        group: `${english ? 'Group' : '分组'} ${Math.floor(index / 4)}`,
        address1: `北京市公园路 ${index} 号`,
        address2: `上海市公园路 ${index} 号`,
        address3: `杭州市公园路 ${index} 号`,
        description: `北京市公园路 ${index} 号`,
        canExpand: index % 2 === 0,
        cellProps: {
            group: {rowSpan: index % 4 === 0 ? 4 : 0},
            age: {colSpan: index % 4 === 0 ? 2 : 1},
            address1: {colSpan: index % 4 === 0 ? 0 : 1},
        },
    }));
    return [rows, Boolean(empty) || length < 1000];
};
