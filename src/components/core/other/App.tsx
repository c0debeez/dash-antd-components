import React from "react";
import { AppProps } from "props/other";
import AppComponent from "../../fragments/App";

/** Ant Design application context for shared Message, Notification, and Modal instances. */
const App = (props: AppProps) => <AppComponent {...props} />;

export default App;
