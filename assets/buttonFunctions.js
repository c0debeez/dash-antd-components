/**
 * Dash Antd Components - Custom Functions
 *
 * Define your custom functions here that can be referenced in Python code.
 * All functions should be added to the window.dashAntdFunctions namespace.
 *
 * Example usage in Python:
 * dac.Button(
 *     "My Button",
 *     styles={"function": "primaryButtonStyles"}
 * )
 */

// Initialize the global namespace
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};


dacfuncs.primaryButtonStyles = function (context) {
    const { props } = context;

    if (props.type === 'primary') {
        return {
            root: {
                backgroundColor: '#171717',
                borderColor: '#171717',
                boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
            },
            content: {
                color: '#fff',
                fontSize: '14px',
                fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
            },
        };
    }

    return {};
};

/**
 * Example: Custom styles function based on danger prop
 */
dacfuncs.dangerButtonStyles = function (context) {
    const { token, props } = context;

    if (props.danger) {
        return {
            root: {
                backgroundColor: token.colorError,
                borderColor: token.colorError,
                boxShadow: `0 2px 8px ${token.colorError}40`,
            },
            content: {
                color: '#fff',
            },
        };
    }

    return {};
};

/**
 * Example: Gradient button styles
 */
dacfuncs.gradientButtonStyles = function (context) {
    const { token } = context;

    return {
        root: {
            background: `linear-gradient(135deg, ${token.colorPrimary} 0%, ${token.colorPrimaryHover} 100%)`,
            border: 'none',
            boxShadow: `0 4px 12px ${token.colorPrimary}40`,
            transition: 'all 0.3s ease',
        },
        content: {
            color: '#fff'
        },
    };
};

/**
 * Example: Custom classNames function based on size
 */
dacfuncs.sizeBasedClassNames = function (context) {
    const { props } = context;

    if (props.size === 'large') {
        return {
            root: 'custom-large-button',
            content: 'custom-large-content',
        };
    }

    if (props.size === 'small') {
        return {
            root: 'custom-small-button',
            content: 'custom-small-content',
        };
    }

    return {};
};

/**
 * Example: Rounded button classNames
 */
dacfuncs.roundedClassNames = function () {
    return {
        root: '!rounded-full',
        content: 'font-semibold',
    };
};

/**
 * Example: Dynamic styles based on multiple props
 */
dacfuncs.dynamicButtonStyles = function (context) {
    const { token, props } = context;
    const styles = {
        root: {},
        content: {},
    };

    // Base styles
    styles.root.transition = 'all 0.3s ease';

    // Size-based styles
    if (props.size === 'large') {
        styles.root.padding = '12px 24px';
        styles.content.fontSize = '16px';
    } else if (props.size === 'small') {
        styles.root.padding = '4px 12px';
        styles.content.fontSize = '12px';
    }

    // Type-based styles
    if (props.type === 'primary') {
        styles.root.backgroundColor = token.colorPrimary;
        styles.root.borderColor = token.colorPrimary;
        styles.content.color = '#fff';
    }

    // Ghost styles
    if (props.ghost) {
        styles.root.backgroundColor = 'transparent';
        styles.content.color = token.colorPrimary;
    }

    // Disabled styles
    if (props.disabled) {
        styles.root.opacity = 0.5;
        styles.root.cursor = 'not-allowed';
    }

    return styles;
};

/**
 * Example: Animated hover styles
 */
dacfuncs.animatedButtonStyles = function (context) {
    const { token } = context;

    return {
        root: {
            position: 'relative',
            overflow: 'hidden',
            transition: 'all 0.3s ease',
            '&:hover': {
                transform: 'translateY(-2px)',
                boxShadow: `0 6px 16px ${token.colorPrimary}30`,
            },
        },
        content: {
            position: 'relative',
            zIndex: 1,
        },
    };
};


