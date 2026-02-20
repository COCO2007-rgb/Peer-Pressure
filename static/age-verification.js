/**
 * Peerlytix - Age Verification & Authentication Logic
 * Handles user signup, login, OTP verification via EmailJS, and form validation.
 */
document.addEventListener("DOMContentLoaded", () => {
    // Initialize EmailJS
    try {
        // Replace with your public key if this one is incorrect
        emailjs.init("m0gfg5m2b0i9nXxb7");
    } catch (e) {
        console.error("EmailJS init failed", e);
    }

    // --- OTP STATE ---
    let otpVerified = false;
    let generatedOTP = ""; // Legacy/Fallback

    // --- ELEMENTS ---
    const tabSignup = document.getElementById("tab-signup");
    const tabSignin = document.getElementById("tab-signin");
    const formTitle = document.getElementById("formTitle");
    const signupFields = document.getElementById("signup-fields");
    const signinFields = document.getElementById("signin-fields");

    // Buttons
    const signupBtn = document.getElementById("signupBtn");
    const signinBtn = document.getElementById("signinBtn");

    // Status
    const statusMsg = document.getElementById("statusMsg");
    const loader = document.getElementById("loader");

    // Inputs (Signup)
    const fname = document.getElementById("fname");
    const lname = document.getElementById("lname");
    const age = document.getElementById("age");
    const gender = document.getElementById("gender");
    const mobile = document.getElementById("mobile");
    const email = document.getElementById("email");
    const signupUsername = document.getElementById("signupUsername");
    const signupPassword = document.getElementById("signupPassword");

    // Inputs (Signin)
    const signinUsername = document.getElementById("signinUsername");
    const signinPassword = document.getElementById("signinPassword");

    // Validation Msgs
    const fnameMsg = document.getElementById("fname-msg");
    const lnameMsg = document.getElementById("lname-msg");
    const ageMsg = document.getElementById("age-msg");
    const mobileMsg = document.getElementById("mobile-msg");
    const emailMsg = document.getElementById("email-msg");
    const usernameMsg = document.getElementById("username-msg");
    const genderMsg = document.getElementById("gender-msg");

    let isSignupMode = true;
    // Removed duplicate otpVerified and generatedOTP declarations here

    // --- ROLE & AGE DEFAULT ---
    const urlParams = new URLSearchParams(window.location.search);
    const roleParam = urlParams.get("role") || "Child";

    // Set default and min/max age
    const ageDefaults = {
        "child": { def: 8, min: 8, max: 12 },
        "teen": { def: 13, min: 13, max: 17 },
        "adult": { def: 18, min: 18, max: 25 },
        "adultplus": { def: 26, min: 26, max: 60 }
    };

    const roleKey = roleParam.toLowerCase();
    const ageConfig = ageDefaults[roleKey] || ageDefaults["child"];

    if (age) {
        age.value = ageConfig.def;
        age.min = ageConfig.min;
        age.max = ageConfig.max;

        // Add hard constraint on input
        age.addEventListener("change", () => {
            let val = parseInt(age.value);
            if (val < ageConfig.min) age.value = ageConfig.min;
            if (val > ageConfig.max) age.value = ageConfig.max;
        });
    }

    // --- HELPER FUNCTIONS ---
    function showMsg(text, type = 'error') {
        statusMsg.innerText = text;
        statusMsg.style.color = type === 'success' ? '#198754' : '#dc3545';
        statusMsg.style.display = 'block';
    }

    // --- TAB NAVIGATION ---
    // Switches between Signup and Signin views.
    tabSignup.addEventListener("click", () => {
        isSignupMode = true;
        tabSignup.classList.add("active");
        tabSignin.classList.remove("active");
        signupFields.classList.remove("hidden");
        signinFields.classList.add("hidden");
        signupBtn.classList.remove("hidden");
        signinBtn.classList.add("hidden");
        formTitle.innerText = "Create Account";
        statusMsg.innerText = "";
    });

    tabSignin.addEventListener("click", () => {
        isSignupMode = false;
        tabSignin.classList.add("active");
        tabSignup.classList.remove("active");
        signinFields.classList.remove("hidden");
        signupFields.classList.add("hidden");
        signinBtn.classList.remove("hidden");
        signupBtn.classList.add("hidden");
        formTitle.innerText = "Welcome Back";
        statusMsg.innerText = "";
    });

    // --- ELEMENT REFS ---
    // (Previous code remains, but adding missing vars if any)

    // --- ROLE & AGE DEFAULT ---
    // --- ELEMENTS ---
    // (Previous code remains)

    // --- ROLE & AGE DEFAULT ---
    const role = new URLSearchParams(window.location.search).get("role");

    // --- VALIDATION LOGIC ---
    function validateInput(input, msgEl, type) {
        const val = input.value.trim();
        let error = "";
        let valid = true;

        if (type === "text") {
            if (!val) {
                valid = false;
                if (input.id === 'fname') error = "First name is required.";
                else if (input.id === 'lname') error = "Last name is required.";
                else error = "This field is required.";
            } else if (/\d/.test(val)) {
                valid = false;
                error = "Name cannot contain numbers.";
            }
        } else if (type === "mobile") {
            if (val.length === 0) {
                valid = false; error = "Mobile number is required.";
            } else if (!/^\d{10}$/.test(val)) {
                valid = false; error = "Mobile number must be 10 digits.";
            }
        } else if (type === "age") {
            if (!val) {
                valid = false; error = "Age is required.";
            } else if (isNaN(parseInt(val))) {
                valid = false; error = "Age must be a number.";
            }
        }

        if (!valid) {
            msgEl.innerText = error;
            msgEl.style.display = 'block'; // Ensure visible
            input.classList.add("invalid-input");
            input.classList.remove("valid-input");
        } else {
            msgEl.innerText = "";
            msgEl.style.display = 'none';
            input.classList.remove("invalid-input");
            input.classList.add("valid-input");
        }
        checkAllValid();
    }

    function checkAllValid() {
        if (!isSignupMode) return;

        const isFname = fname.value.trim().length > 0 && !/\d/.test(fname.value);
        const isLname = lname.value.trim().length > 0 && !/\d/.test(lname.value);

        const ageVal = parseInt(age.value);
        const isAge = !isNaN(ageVal) && ageVal >= ageConfig.min && ageVal <= ageConfig.max;

        const isGender = (gender && gender.value && gender.value.length > 0);
        const isMobile = /^\d{10}$/.test(mobile.value.trim());
        const isEmail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value.trim());

        if (isFname && isLname && isAge && isGender && isMobile && isEmail && otpVerified) {
            signupUsername.disabled = false;
            signupPassword.disabled = false;
        } else {
            signupUsername.disabled = true;
            signupPassword.disabled = true;
        }
    }

    // --- PASSWORD TOGGLE (Signup) ---
    // Note: The HTML has toggleSigninPassword too, need to handle both.
    const toggleSignupPass = document.getElementById("togglePassword"); // ID in HTML is togglePassword (inside signup fields? wait, let me check HTML)
    // HTML check: 
    // Signup Pass ID: signupPassword (it has NO toggle button in HTML step 540 view? let me check step 540 view carefully)
    // Wait, Step 540 view lines 529-533 for Signup Password just has input. No toggle button.
    // Lines 542-548 for Signin Password has toggleSigninPassword.
    // I need to add toggle button to Signup Password in HTML too. I'll do that in next step.

    // But assuming I add it, I'll add listener here.
    // Actually, I should update HTML first for toggle button.

    // Let's stick to updating JS for now.

    // --- EVENT LISTENERS ---
    fname.addEventListener("input", () => validateInput(fname, fnameMsg, "text"));
    fname.addEventListener("blur", () => validateInput(fname, fnameMsg, "text"));

    lname.addEventListener("input", () => validateInput(lname, lnameMsg, "text"));
    lname.addEventListener("blur", () => validateInput(lname, lnameMsg, "text"));

    mobile.addEventListener("input", (e) => {
        e.target.value = e.target.value.replace(/\D/g, ''); // Numeric only
        validateInput(mobile, mobileMsg, "mobile");
    });
    mobile.addEventListener("blur", () => validateInput(mobile, mobileMsg, "mobile"));

    age.addEventListener("input", () => validateInput(age, ageMsg, "age"));
    email.addEventListener("input", (e) => {
        // Enable/Disable OTP Btn
        const val = e.target.value;
        const isValidEmail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val);
        if (sendOtpBtn) {
            sendOtpBtn.disabled = !isValidEmail;
            if (isValidEmail) {
                sendOtpBtn.classList.remove('secondary');
                sendOtpBtn.style.background = "linear-gradient(to right, #4e54c8, #8f94fb)";
                sendOtpBtn.style.color = "white";
            } else {
                sendOtpBtn.classList.add('secondary');
                sendOtpBtn.style.background = ""; // Reset inline
                sendOtpBtn.style.color = "";
            }
        }
        checkAllValid();
    });
    age.addEventListener("blur", () => validateInput(age, ageMsg, "age"));
    email.addEventListener("blur", checkAllValid);

    // --- CUSTOM GENDER DROPDOWN LOGIC ---
    const genderDisplay = document.getElementById("genderDisplay");
    const genderOptions = document.getElementById("customGenderOptions");
    // genderHidden (gender) and genderMsg are already declared at the top of the script.
    const options = document.querySelectorAll(".custom-option");
    const arrow = document.querySelector(".custom-arrow");

    // Toggle Dropdown
    if (genderDisplay) {
        genderDisplay.addEventListener("click", (e) => {
            e.stopPropagation();
            genderOptions.classList.toggle("show");

            // Rotate Arrow
            if (genderOptions.classList.contains("show")) {
                arrow.style.transform = "translateY(-50%) rotate(180deg)";
            } else {
                arrow.style.transform = "translateY(-50%) rotate(0deg)";
            }
        });

        // Close on click outside
        document.addEventListener("click", (e) => {
            if (!genderDisplay.contains(e.target) && !genderOptions.contains(e.target)) {
                genderOptions.classList.remove("show");
                arrow.style.transform = "translateY(-50%) rotate(0deg)";
            }
        });

        // Option Selection
        options.forEach(opt => {
            opt.addEventListener("click", (e) => {
                e.stopPropagation();
                const val = opt.getAttribute("data-value");
                const text = opt.innerText.trim();

                // Update UI
                genderDisplay.value = text;
                gender.value = val; // Using the pre-declared 'gender' variable

                // Active State
                options.forEach(o => o.classList.remove("selected"));
                opt.classList.add("selected");

                // Close Menu
                genderOptions.classList.remove("show");
                arrow.style.transform = "translateY(-50%) rotate(0deg)";

                // Clear Error
                genderDisplay.classList.remove("invalid-input");
                genderDisplay.classList.add("valid-input");
                genderMsg.innerText = "";

                checkAllValid();
            });
        });
    }

    // --- EMAIL PROGRESS BAR ---
    const progressBar = document.getElementById("progressBar");

    email.addEventListener("input", () => {
        const val = email.value.trim();
        let width = 0;
        let isValid = false;

        if (val.length > 0) width = 10;
        if (val.length > 3) width = 30;
        if (val.includes("@")) width = 60;
        if (val.includes("@") && val.includes(".")) width = 80;
        if (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val)) {
            width = 100;
            isValid = true;
        }

        progressBar.style.width = width + "%";
        if (isValid) {
            progressBar.classList.add("valid");
        } else {
            progressBar.classList.remove("valid");
        }
        checkAllValid();
    });

    // --- OTP (ONE-TIME PASSWORD) SYSTEM ---
    // Manages OTP generation, sending via EmailJS, and expiration timer.
    const sendOtpBtn = document.getElementById("sendOtpBtn");
    const verifyOtpBtn = document.getElementById("verifyOtpBtn");
    const otpSection = document.getElementById("otpSection");
    const resendOtpLink = document.getElementById("resendOtpLink"); // Ensure this ID exists in HTML
    const timerEl = document.getElementById("timer"); // Ensure this ID exists
    const otpInputs = document.querySelectorAll(".otp-input");

    let otpTimerInterval;
    const OTP_EXPIRY_TIME = 60; // seconds

    // OTP Input Auto-Focus
    otpInputs.forEach((input, index) => {
        input.addEventListener("input", (e) => {
            if (e.target.value.length === 1 && index < otpInputs.length - 1) {
                otpInputs[index + 1].focus();
            }
        });
        input.addEventListener("keydown", (e) => {
            if (e.key === "Backspace" && e.target.value.length === 0 && index > 0) {
                otpInputs[index - 1].focus();
            }
        });
    });

    // --- CONSOLIDATED OTP SENDING LOGIC ---
    async function triggerOtpSend() {
        const emailVal = email.value.trim();
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(emailVal)) {
            showMsg("Please enter a valid email address.", "error");
            return;
        }

        // Generate 6-digit OTP
        const otp = Math.floor(100000 + Math.random() * 900000).toString();
        generatedOTP = otp;

        // Store for verification (invalidates old immediately)
        const expiry = Date.now() + (OTP_EXPIRY_TIME * 1000);
        localStorage.setItem("peerlytix_otp_expiry", expiry);
        localStorage.setItem("peerlytix_otp", otp);

        const templateParams = {
            to_email: emailVal,
            otp: otp,
            message: otp
        };

        sendOtpBtn.innerText = "Sending...";
        sendOtpBtn.disabled = true;

        try {
            // Using the service ID as previously established
            await emailjs.send("joshi'sService", 'OTP_Temp', templateParams);

            showMsg("OTP Sent Successfully!", "success");
            sendOtpBtn.innerText = "OTP Sent";
            otpSection.classList.remove("hidden");
            startOtpTimer(OTP_EXPIRY_TIME);

            // Style Verify Button to Gold Premium
            if (verifyOtpBtn) {
                verifyOtpBtn.classList.add("gold-premium");
            }
        } catch (err) {
            console.error("EmailJS Error:", err);
            const errorDetail = (err && err.text) ? err.text : "Check configuration";
            showMsg(`Failed to send OTP: ${errorDetail}`, "error");
            sendOtpBtn.innerText = "Send OTP";
            sendOtpBtn.disabled = false;
            console.log("DEV FALLBACK OTP:", otp);
        }
    }

    if (sendOtpBtn) {
        sendOtpBtn.addEventListener("click", triggerOtpSend);
    }

    if (resendOtpLink) {
        resendOtpLink.addEventListener("click", () => {
            if (!resendOtpLink.classList.contains("disabled")) {
                // Clear inputs for new OTP
                otpInputs.forEach(input => input.value = "");
                if (otpInputs.length > 0) otpInputs[0].focus();

                // Reset states
                otpVerified = false;
                checkAllValid();

                // Hidden immediately to show it's working
                resendOtpLink.classList.add("hidden");

                // Trigger main send logic (generates new OTP and sends it)
                triggerOtpSend();
            }
        });
    }

    function startOtpTimer(duration) {
        clearInterval(otpTimerInterval);
        let timer = duration;
        if (timerEl) {
            timerEl.classList.remove("hidden");
            timerEl.style.color = "var(--primary)";
            timerEl.style.fontWeight = "600";
        }
        if (resendOtpLink) {
            resendOtpLink.classList.add("disabled");
            resendOtpLink.classList.add("hidden"); // Ensure it's hidden while timer runs
            resendOtpLink.classList.remove("gold-premium");
            resendOtpLink.style.pointerEvents = "none";
            resendOtpLink.style.opacity = "0.7";
        }

        otpTimerInterval = setInterval(() => {
            let seconds = parseInt(timer % 60, 10);
            if (timerEl) timerEl.textContent = `Resend available in ${seconds}s`;

            if (--timer < 0) {
                clearInterval(otpTimerInterval);
                if (timerEl) timerEl.textContent = "OTP Expired. You can resend now.";
                if (resendOtpLink) {
                    resendOtpLink.classList.remove("disabled");
                    resendOtpLink.classList.add("gold-premium");
                    resendOtpLink.classList.remove("hidden");
                    resendOtpLink.style.pointerEvents = "auto";
                    resendOtpLink.style.opacity = "1";
                    resendOtpLink.innerText = "Resend OTP Now";

                }
                localStorage.removeItem("peerlytix_otp");
                localStorage.removeItem("peerlytix_otp_expiry");
            }
        }, 1000);

    }

    if (verifyOtpBtn) {
        verifyOtpBtn.addEventListener("click", () => {
            // Check Expiry
            const expiry = localStorage.getItem("peerlytix_otp_expiry");
            if (!expiry || Date.now() > parseInt(expiry)) {
                showMsg("OTP expired. Please resend.", "error");
                return;
            }

            // Collect OTP
            let entered = "";
            otpInputs.forEach(i => entered += i.value);

            if (entered.length < 6) {
                showMsg("Please enter all 6 digits.", "error");
                return;
            }

            verifyOtpBtn.innerText = "Verifying...";
            verifyOtpBtn.disabled = true;

            // Verify locally (since EmailJS doesn't verify)
            const storedOtp = localStorage.getItem("peerlytix_otp") || generatedOTP;

            if (entered === storedOtp) {
                otpVerified = true;
                showMsg("OTP Verified Successfully!", "success");
                verifyOtpBtn.innerText = "Verified";
                verifyOtpBtn.disabled = true;
                verifyOtpBtn.style.background = "#198754";
                verifyOtpBtn.style.color = "white";

                otpInputs.forEach(i => i.disabled = true);
                if (timerEl) timerEl.classList.add("hidden");
                checkAllValid();
            } else {
                showMsg("Invalid OTP code", "error");
                verifyOtpBtn.innerText = "Verify OTP";
                verifyOtpBtn.disabled = false;

                const container = document.querySelector(".otp-container");
                if (container) {
                    container.classList.add("shake");
                    setTimeout(() => container.classList.remove("shake"), 500);
                }
            }
        });
    }

    // --- SUBMIT LOGIC ---
    if (signupBtn) {
        signupBtn.addEventListener("click", async () => {
            showMsg("");

            if (signupUsername.disabled) {
                showMsg("Please fill all details correctly first.");
                return;
            }
            if (!signupUsername.value || !signupPassword.value) {
                showMsg("Username and Password required.");
                return;
            }

            loader.style.display = "block";

            const userData = {
                fname: fname.value.trim(),
                lname: lname.value.trim(),
                age: age.value.trim(),
                gender: gender.value || "Other",
                mobile: mobile.value.trim(),
                email: email.value.trim(),
                username: signupUsername.value.trim(),
                password: signupPassword.value.trim(),
                role: new URLSearchParams(window.location.search).get("role") || "Child"
            };

            try {
                const res = await fetch("/save_user", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(userData)
                });
                const data = await res.json();

                loader.style.display = "none";

                if (data.success) {
                    showMsg("Account Created!", "success");
                    setTimeout(() => window.location.href = "/" + userData.role.toLowerCase(), 1500);
                } else {
                    showMsg(data.message);
                }
            } catch (e) {
                loader.style.display = "none";
                showMsg("Server Error");
            }
        });
    }

    if (signinBtn) {
        signinBtn.addEventListener("click", async () => {
            showMsg("");
            const u = signinUsername.value.trim();
            const p = signinPassword.value.trim();

            if (!u || !p) { showMsg("Enter username and password"); return; }

            loader.style.display = "block";

            try {
                const res = await fetch("/login_user", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ userId: u, password: p })
                });
                const data = await res.json();
                loader.style.display = "none";

                if (data.success) {
                    showMsg("Login Successful", "success");
                    localStorage.setItem("peerlytix_name", data.name);
                    setTimeout(() => window.location.href = "/" + data.role.toLowerCase(), 1000);
                } else {
                    showMsg(data.message);
                }
            } catch (e) {
                loader.style.display = "none";
                showMsg("Server Error");
            }
        });
    }

    // --- PASSWORD TOGGLE ---
    function setupToggle(toggleId, passId) {
        const toggleBtn = document.getElementById(toggleId);
        const passInput = document.getElementById(passId);
        if (toggleBtn && passInput) {
            toggleBtn.addEventListener('click', () => {
                const type = passInput.getAttribute('type') === 'password' ? 'text' : 'password';
                passInput.setAttribute('type', type);
                toggleBtn.innerHTML = type === 'password' ? '<i class="fas fa-eye"></i>' : '<i class="fas fa-eye-slash"></i>';
            });
        }
    }

    // Setup for both
    setupToggle('toggleSignupPassword', 'signupPassword');
    setupToggle('toggleSigninPassword', 'signinPassword');
    // Note: 'togglePassword' was used in HTML for signup in old version, but I'll update HTML to use 'toggleSignupPassword' to be explicit or match existing. 
    // Wait, Step 540 lines 545 shows `toggleSigninPassword`. 
    // Step 540 lines 530 shows `signupPassword` has NO toggle button yet. 
    // I will add one with id `toggleSignupPassword`.

});
