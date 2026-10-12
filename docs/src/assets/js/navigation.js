(() => {
window.dash_clientside = window.dash_clientside || {};
window.dash_clientside.docs = window.dash_clientside.docs || {};

const docsChrome = window.dash_clientside.docs;
const docsNoUpdate = () => window.dash_clientside.no_update;
const docsComponent = (type, props, namespace = 'dash_antd_components') => ({namespace, type, props});
const docsPath = (index, path) => `${(index.base || '/').replace(/\/$/, '')}${path}`;

docsChrome.parseRoute = function(pathname, hash, index, previousRoute) {
    if (!index) return [docsNoUpdate(), docsNoUpdate()];
    const path = (pathname || '/').replace(/\/+$/, '') || '/';
    const triggered = window.dash_clientside.callback_context.triggered || [];
    const routeResult = (route, nextPath = docsNoUpdate()) => [
        previousRoute && previousRoute.kind === route.kind && previousRoute.key === route.key
            ? docsNoUpdate() : route,
        nextPath,
    ];
    if (triggered.length === 1 && triggered[0].prop_id === 'location.hash' && path.includes('/components/')) {
        return [docsNoUpdate(), docsNoUpdate()];
    }
    if (path === '/') return routeResult({kind: 'overview', key: null});
    if (path.includes('/examples/')) {
        const key = path.split('/').pop();
        if (Object.hasOwn(index.demos, key)) return routeResult({kind: 'example', key});
    }
    if (path.includes('/components/')) {
        const key = path.split('/').pop();
        if (Object.hasOwn(index.pages, key)) return routeResult({kind: 'component', key});
    }
    if (path.endsWith('/components') && hash) {
        const legacyKey = hash.replace(/^#+/, '');
        const pageKey = index.demos[legacyKey] || legacyKey;
        if (Object.hasOwn(index.pages, pageKey)) {
            return routeResult({kind: 'component', key: pageKey}, docsPath(index, `/components/${pageKey}`));
        }
    }
    return routeResult({kind: 'not-found', key: null});
};

docsChrome.searchResults = function(value, localeValue, previousItems, activeKey, index, labelsByLocale, chromeByLocale) {
    const query = (value || '').trim().toLowerCase();
    if (!index) return [docsNoUpdate(), docsNoUpdate(), docsNoUpdate(), true];
    const locale = localeValue === 'en-us' ? 'en-us' : 'zh-cn';
    const labels = labelsByLocale[locale];
    const chrome = chromeByLocale[locale];
    const groups = [];
    const matchedKeys = new Set();
    for (const category of index.categories) {
        const children = index.search.filter(item => item.category === category.key && item.keywords.includes(query))
            .map(item => {
                matchedKeys.add(item.key);
                return {
                    key: item.key,
                    label: docsComponent('Span', {'data-search-key': item.key, children: labels[item.key]}, 'dash_html_components'),
                    extra: labels[`group-${category.key}`],
                };
            });
        if (children.length) {
            groups.push({key: `search-group-${category.key}`, type: 'group',
                label: labels[`group-${category.key}`], children});
        }
    }
    if (!groups.length) {
        return [[{key: '__empty', label: chrome.search_empty, disabled: true}], '__empty', [], false];
    }
    const selectedKey = matchedKeys.has(activeKey) ? activeKey : groups[0].children[0].key;
    return [groups, selectedKey, [selectedKey], !value];
};

docsChrome.openSearchResult = function(_clicks, activeKey, index) {
    if (!index || !Object.hasOwn(index.pages, activeKey)) return [docsNoUpdate(), docsNoUpdate()];
    return [docsPath(index, `/components/${activeKey}`), ''];
};

docsChrome.syncBreadcrumb = function(route, localeValue, index, labelsByLocale, previousItems) {
    if (!index) return [docsNoUpdate(), docsNoUpdate()];
    const locale = localeValue === 'en-us' ? 'en-us' : 'zh-cn';
    const labels = labelsByLocale[locale];
    const space = (icon, label) => docsComponent('Space', {
        children: [docsComponent('Icon', {children: null, icon}), label], size: 'small',
    });
    const items = [{key: 'home', title: space('dashboard-outlined', labels.overview), href: docsPath(index, '/')}];
    const key = route && route.key;
    const page = index.pages[key];
    if (page) {
        items[0].className = 'max-md:hidden';
        const category = index.categories.find(item => item.key === page.category);
        items.push({key: `category-${page.category}`,
            title: space(category.icon, labels[`group-${page.category}`])});
        const ancestors = [];
        let parent = page.parent;
        while (parent && index.pages[parent]) {
            ancestors.unshift(parent);
            parent = index.pages[parent].parent;
        }
        for (const ancestor of ancestors) {
            items.push({key: `page-${ancestor}`, title: space(index.pages[ancestor].icon, labels[ancestor]),
                href: docsPath(index, `/components/${ancestor}`)});
        }
        items.push({key: `page-${key}`, title: space(page.icon, labels[key])});
    }
    return [JSON.stringify(items) === JSON.stringify(previousItems) ? docsNoUpdate() : items, locale];
};

docsChrome.updateAppearanceChrome = function(preferences, localeValue, previousMenu, chromeByLocale, previousIcon) {
    const value = preferences && typeof preferences === 'object' ? preferences : {};
    const locale = value.locale === 'en-us' || value.locale === 'zh-cn' ? value.locale :
        localeValue === 'en-us' ? 'en-us' : 'zh-cn';
    const labels = chromeByLocale[locale];
    const direction = value.direction === 'rtl' ? 'rtl' : 'ltr';
    const tooltip = labels[direction === 'rtl' ? 'direction_rtl_tooltip' : 'direction_ltr_tooltip'];
    const icon = previousIcon ? JSON.parse(JSON.stringify(previousIcon)) : docsComponent('Icon', {icon: 'swap-outlined'});
    icon.props.style = {...icon.props.style, transform: direction === 'rtl' ? 'scaleX(-1)' : 'scaleX(1)'};
    if (!previousMenu || !Array.isArray(previousMenu.items)) {
        return [tooltip, tooltip, icon, docsNoUpdate()];
    }
    const menu = JSON.parse(JSON.stringify(previousMenu));
    const theme = ['system', 'light', 'dark'].includes(value.theme) ? value.theme : 'system';
    const menuLabels = {'theme-system': 'system_theme', 'theme-light': 'light_theme',
        'theme-dark': 'dark_theme', 'theme-compact': 'compact_theme', 'theme-happy': 'happy_theme'};
    for (const item of menu.items) {
        const labelKey = menuLabels[item.key];
        if (!labelKey) continue;
        const children = item.label.props.children;
        children[0].props.children = labels[labelKey];
        const selected = item.key === `theme-${theme}` ||
            (item.key === 'theme-compact' && Boolean(value.compact)) ||
            (item.key === 'theme-happy' && Boolean(value.happy));
        children[1] = selected ? docsComponent('Badge', {children: null, status: 'processing'}) : null;
    }
    return [tooltip, tooltip, icon,
        JSON.stringify(menu) === JSON.stringify(previousMenu) ? docsNoUpdate() : menu];
};
})();
