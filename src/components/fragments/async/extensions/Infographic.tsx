import React from "react";
import InfographicImpl from "../../Infographic";
import { InfographicProps } from "props/extensions/Infographic";

/** Async forwarding entry for AntV Infographic. */
const Infographic = (props: InfographicProps) => <InfographicImpl {...props} />;

export default Infographic;
