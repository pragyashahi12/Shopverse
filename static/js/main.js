
document.addEventListener("DOMContentLoaded", function () {
    // Automatically update the copyright year if present.
    const yearElement = document.getElementById("current-year");

    if (yearElement) {
        yearElement.textContent = new Date().getFullYear();
    }

    // Reveal cards and sections when they enter the viewport.
    const revealElements = document.querySelectorAll(
        ".category-card, .product-card, .section-title, .empty-products"
    );

    revealElements.forEach(function (element) {
        element.classList.add("reveal");
    });

    // Fallback for browsers without IntersectionObserver.
    if (!("IntersectionObserver" in window)) {
        revealElements.forEach(function (element) {
            element.classList.add("is-visible");
        });
        return;
    }

    const observer = new IntersectionObserver(
        function (entries, observerInstance) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add("is-visible");
                    observerInstance.unobserve(entry.target);
                }
            });
        },
        {
            threshold: 0.12
        }
    );

    revealElements.forEach(function (element) {
        observer.observe(element);
    });
});



/* ===== Shopverse Chatbot Functionality ===== */

document.addEventListener("DOMContentLoaded", function () {
    const toggle = document.getElementById("chatbot-toggle");
    const chatWindow = document.getElementById("chatbot-window");
    const closeButton = document.getElementById("chatbot-close");
    const chatForm = document.getElementById("chatbot-form");
    const chatInput = document.getElementById("chatbot-input");
    const messages = document.getElementById("chatbot-messages");

    // Chatbot elements are not present on every page.
    if (!toggle || !chatWindow || !closeButton ||
        !chatForm || !chatInput || !messages) {
        return;
    }

    toggle.addEventListener("click", function () {
        chatWindow.classList.toggle("d-none");

        if (!chatWindow.classList.contains("d-none")) {
            chatInput.focus();
        }
    });

    closeButton.addEventListener("click", function () {
        chatWindow.classList.add("d-none");
    });

    function addMessage(text, sender) {
        const message = document.createElement("div");
        message.classList.add("chat-message", sender);
        message.textContent = text;
        messages.appendChild(message);
        messages.scrollTop = messages.scrollHeight;
    }

    
    const faqs = [
        {
            keywords: ["hello", "hi", "hey"],
            answer: "Hello! Welcome to Shopverse. How can I help you today?"
        },
        {
            keywords: ["product", "products", "category"],
            answer: "You can explore available products and categories on the Home page."
        },
        {
            keywords: ["price", "cost", "rate"],
            answer: "Please open the product details page to check its current price."
        },
        {
            keywords: ["search", "find"],
            answer: "Use the search bar on the Home page to find your favorite products."
        },
        {
            keywords: ["cart", "add to cart"],
            answer: "Click Add to Cart on a product to add it to your shopping cart."
        },
        {
            keywords: ["wishlist", "favorite", "favourite"],
            answer: "Use the Wishlist feature to save products for later."
        },
        {
            keywords: ["signup", "register", "create account"],
            answer: "Click Sign Up in the navigation bar and complete the registration form."
        },
        {
            keywords: ["login", "sign in", "password"],
            answer: "Click Login in the navigation bar to access your account."
        },
        {
            keywords: ["checkout", "place order"],
            answer: "Add products to your Cart, click Proceed to Checkout, enter your delivery details, and submit your order."
        },
        {
            keywords: ["payment", "pay"],
            answer: "Shopverse currently uses a demo payment flow. No real money is charged."
        },
        {
            keywords: ["delivery", "shipping"],
            answer: "Delivery times depend on the store's shipping policy. Contact store support for confirmed delivery information."
        },
        {
            keywords: ["track", "tracking", "order status", "my orders"],
            answer: "Log in to your account and open My Orders to check your order status."
        },
        {
            keywords: ["cancel", "cancellation"],
            answer: "Order cancellation depends on your order status and the store's policy. Please contact store support."
        },
        {
            keywords: ["return", "refund", "exchange", "replacement"],
            answer: "Please check the store's return and refund policy before requesting a return or exchange."
        },
        {
            keywords: ["contact", "support", "help", "customer care"],
            answer: "For account-specific issues, please contact the Shopverse store administrator."
        }
    ];

    const quickReplyButtons = document.querySelectorAll(
    "#chatbot-quick-replies button"
);

quickReplyButtons.forEach(function (button) {
    button.addEventListener("click", function () {
        chatInput.value = button.dataset.question;
        chatForm.requestSubmit();
    });
});
    chatForm.addEventListener("submit", function (event) {
        event.preventDefault();

        const question = chatInput.value.trim();
        if (!question) return;

        addMessage(question, "user-message");
        chatInput.value = "";

        const normalizedQuestion = question.toLowerCase();

        const matchedFaq = faqs.find(function (faq) {
            return faq.keywords.some(function (keyword) {
                return normalizedQuestion.includes(keyword);
            });
        });

        if (matchedFaq) {
            addMessage(matchedFaq.answer, "bot-message");
        } else {
            addMessage(
                "Sorry, I don't have an answer for that yet. Please contact the Shopverse store administrator for help.",
                "bot-message"
            );
        }
    });

});
