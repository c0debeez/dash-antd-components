import React from "react";
import LottieImpl from "../../Lottie";
import { LottieProps } from "props/extensions/Lottie";

/** Async forwarding entry for Lottie. */
const Lottie = (props: LottieProps) => <LottieImpl {...props} />;

export default Lottie;
