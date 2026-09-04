import React from "react";

export type DashStyle = Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any

export interface DashBaseProps {
    /** Unique ID to identify this component in Dash callbacks. */
    id?: string;
    /** A unique identifier for the component, used to improve performance by React.js while rendering components. See https://reactjs.org/docs/lists-and-keys.html for more info */
    key?: React.Key;
    /** Update props to trigger callbacks. */
    setProps: (props: Record<string, any>) => void; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Wild card data attributes */
    "data-*"?: string;
    /** Wild card aria attributes */
    "aria-*"?: string;
    /** CSS style */
    style?: DashStyle;
    /** className of the component */
    className?: string;
    /** Tab index */
    tabIndex?: number;
    /** ARIA role applied to the root element. */
    role?: string;
    /** Text direction applied to the root element. */
    dir?: "ltr" | "rtl" | "auto";
    /** Language applied to the root element. */
    lang?: string;
    /** Whether the root element is hidden. */
    hidden?: boolean;
    /** Object that holds the loading state object coming from dash-renderer */
    loading_state?: {
        /** Determines if the component is loading or not */
        is_loading: boolean;
        /** Holds which property is loading */
        prop_name: string;
        /** Holds the name of the component that is loading */
        component_name: string;
    };
}

export interface PersistenceProps {
    /**
     * Enable persistence for user-controlled state when the component or page
     * is refreshed. The state properties to persist are selected with
     * `persisted_props`.
     */
    persistence?: boolean | string | number;
    /**
     * Names of controlled properties whose user interactions should persist,
     * such as `value`, `checked`, `activeKey`, or `fileList`.
     */
    persisted_props?: Array<string>;
    /**
     * Where persisted user changes will be stored:
     * memory: only kept in memory, reset on page refresh.
     * local: window.localStorage, data is kept after the browser quit.
     * session: window.sessionStorage, data is cleared once the browser quit.
     */
    persistence_type?: "local" | "session" | "memory";
}

export interface DebounceProps {
    /** An integer that represents the number of times that this element has lost focus */
    n_blur?: number;
    /** An integer that represents the number of times that this element has been submitted */
    n_submit?: number;
    /** (boolean | number; default False): If True, changes to input will be sent back to the Dash server only on enter or when losing focus. If it's False, it will send the value back on every change. If a number, it will not send anything back to the Dash server until the user has stopped typing for that number of milliseconds. */
    debounce?: boolean | number;
}
