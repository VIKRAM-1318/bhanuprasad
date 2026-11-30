(function () {
  var reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var canHover = window.matchMedia && window.matchMedia("(hover: hover)").matches;
  var yearNode = document.getElementById("year");

  if (yearNode) {
    yearNode.textContent = String(new Date().getFullYear());
  }

  // Profile photo fallback without an inline onerror handler: if the image
  // fails to load (or already failed before this deferred script ran),
  // hide it and show the text fallback in the frame.
  var profilePhoto = document.querySelector(".profile-photo");
  if (profilePhoto) {
    var hidePhoto = function () {
      profilePhoto.style.display = "none";
      if (profilePhoto.parentElement) {
        profilePhoto.parentElement.classList.add("no-photo");
      }
    };
    profilePhoto.addEventListener("error", hidePhoto);
    if (profilePhoto.complete && profilePhoto.naturalWidth === 0) {
      hidePhoto();
    }
  }

  var revealNodes = document.querySelectorAll("[data-reveal]");
  function revealAll() {
    revealNodes.forEach(function (node) {
      node.classList.add("is-visible");
    });
  }

  if (!reducedMotion && "IntersectionObserver" in window) {
    var revealObserver = new IntersectionObserver(function (entries, observer) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.18 });

    revealNodes.forEach(function (node) {
      revealObserver.observe(node);
    });
  } else {
    revealAll();
  }

  var counters = document.querySelectorAll("[data-counter]");
  function runCounter(node) {
    if (node.dataset.done === "1") {
      return;
    }

    node.dataset.done = "1";
    var target = Number(node.dataset.counter || 0);
    var suffix = node.dataset.suffix || "";

    if (reducedMotion) {
      node.textContent = String(target) + suffix;
      return;
    }

    var start = performance.now();
    var duration = 1200;

    function draw(now) {
      var progress = Math.min((now - start) / duration, 1);
      var value = (target % 1 === 0) ? Math.floor(target * progress) : (target * progress).toFixed(2);
      node.textContent = String(value) + suffix;
      if (progress < 1) {
        requestAnimationFrame(draw);
      } else {
        node.textContent = String(target) + suffix;
      }
    }

    requestAnimationFrame(draw);
  }

  if (!reducedMotion && "IntersectionObserver" in window) {
    var counterObserver = new IntersectionObserver(function (entries, observer) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          runCounter(entry.target);
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.5 });

    counters.forEach(function (node) {
      counterObserver.observe(node);
    });
  } else {
    counters.forEach(runCounter);
  }

  if (!reducedMotion && canHover) {
    var cards = document.querySelectorAll(".tilt-card");
    cards.forEach(function (card) {
      card.addEventListener("mousemove", function (event) {
        var rect = card.getBoundingClientRect();
        var x = (event.clientX - rect.left) / rect.width;
        var y = (event.clientY - rect.top) / rect.height;
        var rotateX = (0.5 - y) * 8;
        var rotateY = (x - 0.5) * 10;
        card.style.transform = "perspective(900px) rotateX(" + rotateX.toFixed(2) + "deg) rotateY(" + rotateY.toFixed(2) + "deg)";
      });

      card.addEventListener("mouseleave", function () {
        card.style.transform = "perspective(900px) rotateX(0deg) rotateY(0deg)";
      });
    });
  }

  var contactForm = document.getElementById("contact-form");
  var formStatus = document.getElementById("form-status");
  if (contactForm) {
    contactForm.addEventListener("submit", function (event) {
      event.preventDefault();

      var nameInput = contactForm.querySelector('input[name="name"]');
      var emailInput = contactForm.querySelector('input[name="email"]');
      var messageInput = contactForm.querySelector('textarea[name="message"]');

      var name = (nameInput && nameInput.value ? nameInput.value : "").trim();
      var email = (emailInput && emailInput.value ? emailInput.value : "").trim();
      var message = (messageInput && messageInput.value ? messageInput.value : "").trim();

      var emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
      if (!name || !emailOk || !message) {
        if (formStatus) {
          formStatus.textContent = "Please enter valid name, email, and message.";
        }
        return;
      }

      var subject = encodeURIComponent("Portfolio Contact - " + name);
      var body = encodeURIComponent(
        "Name: " + name + "\n" +
        "Email: " + email + "\n\n" +
        "Message:\n" + message
      );

      window.location.href = "mailto:bhaunbalagondla@gmail.com?subject=" + subject + "&body=" + body;

      if (formStatus) {
        formStatus.textContent = "If email app did not open, contact me at bhaunbalagondla@gmail.com.";
      }
    });
  }
})();
