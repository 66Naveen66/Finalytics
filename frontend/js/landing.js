// Register GSAP plugins
gsap.registerPlugin(ScrollTrigger);

// Initialize Lenis for smooth scrolling (if available)
let lenis;
if (typeof Lenis !== 'undefined') {
  lenis = new Lenis({
    duration: 1.2,
    easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
    smooth: true,
  });

  function raf(time) {
    lenis.raf(time);
    requestAnimationFrame(raf);
  }
  requestAnimationFrame(raf);

  // Sync Lenis with ScrollTrigger
  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add((time) => {
    lenis.raf(time * 1000);
  });
  gsap.ticker.lagSmoothing(0, 0);
}

// Ensure DOM is loaded
document.addEventListener("DOMContentLoaded", () => {
  initAnimations();
});

function initAnimations() {
  // 1. Hero Reveal Animation
  const heroTl = gsap.timeline();
  
  heroTl.fromTo(".logo-mark, .logo-text, .nav-btn", 
    { y: -20, opacity: 0 }, 
    { y: 0, opacity: 1, duration: 0.8, stagger: 0.1, ease: "power3.out" }
  )
  .fromTo(".badge-wrapper",
    { y: 30, opacity: 0 },
    { y: 0, opacity: 1, duration: 0.8, ease: "power3.out" },
    "-=0.6"
  )
  .fromTo(".hero-title",
    { y: 40, opacity: 0, rotateX: 15 },
    { y: 0, opacity: 1, rotateX: 0, duration: 1, ease: "power4.out" },
    "-=0.6"
  )
  .fromTo(".hero-subtitle",
    { y: 20, opacity: 0 },
    { y: 0, opacity: 1, duration: 0.8, ease: "power3.out" },
    "-=0.8"
  )
  .fromTo(".cta-wrapper",
    { y: 20, opacity: 0 },
    { y: 0, opacity: 1, duration: 0.8, ease: "power3.out" },
    "-=0.6"
  )
  .fromTo(".scroll-indicator",
    { opacity: 0 },
    { opacity: 0.6, duration: 1 },
    "-=0.2"
  );

  // Parallax glow effects
  gsap.to(".bg-glow-1", {
    yPercent: 30,
    ease: "none",
    scrollTrigger: {
      trigger: ".hero-section",
      start: "top top",
      end: "bottom top",
      scrub: true
    }
  });

  gsap.to(".bg-glow-2", {
    yPercent: -40,
    ease: "none",
    scrollTrigger: {
      trigger: ".hero-section",
      start: "top top",
      end: "bottom top",
      scrub: true
    }
  });

  // 2. System Intro
  const introTl = gsap.timeline({
    scrollTrigger: {
      trigger: ".intro-section",
      start: "top 60%",
      end: "bottom top",
      toggleActions: "play none none reverse"
    }
  });

  introTl.fromTo(".text-part-1",
    { y: 50, opacity: 0 },
    { y: 0, opacity: 1, duration: 1, ease: "power3.out" }
  ).fromTo(".text-part-2",
    { y: 50, opacity: 0 },
    { y: 0, opacity: 1, duration: 1, ease: "power3.out" },
    "-=0.5"
  ).fromTo(".highlight-word",
    { color: "rgba(255,255,255,0.2)" },
    { color: "#fff", duration: 0.8, stagger: 0.2 },
    "-=0.5"
  );

  // 3. Feature Sections - Universal Reveal
  gsap.utils.toArray(".feature-section").forEach(section => {
    
    const textGroup = section.querySelector(".feature-text");
    const visualGroup = section.querySelector(".feature-visual");
    
    const tl = gsap.timeline({
      scrollTrigger: {
        trigger: section,
        start: "top 70%",
        toggleActions: "play none none reverse"
      }
    });

    tl.fromTo(textGroup,
      { x: -50, opacity: 0 },
      { x: 0, opacity: 1, duration: 1, ease: "power3.out" }
    );

    if (visualGroup) {
      tl.fromTo(visualGroup,
        { scale: 0.9, opacity: 0, y: 30 },
        { scale: 1, opacity: 1, y: 0, duration: 1.2, ease: "power3.out" },
        "-=0.8"
      );
    }
  });

  // Feature-specific visual animations
  // Doc Intel
  gsap.to(".doc-panel.panel-1", {
    rotateY: 0, rotateX: 0, z: 0, opacity: 1,
    scrollTrigger: {
      trigger: "#doc-intel",
      start: "top 50%",
      end: "center center",
      scrub: 1
    }
  });

  // Market Intel - Draw line
  gsap.fromTo(".chart-path", 
    { strokeDashoffset: 1000 },
    { strokeDashoffset: 0, ease: "power1.inOut",
      scrollTrigger: {
        trigger: "#market-intel",
        start: "top 60%",
        end: "center center",
        scrub: 1.5
      }
    }
  );

  // News Intel - Float
  gsap.to(".card-positive", {
    y: -20,
    duration: 3,
    yoyo: true,
    repeat: -1,
    ease: "sine.inOut"
  });
  
  gsap.to(".card-negative", {
    y: 15,
    duration: 4,
    yoyo: true,
    repeat: -1,
    ease: "sine.inOut",
    delay: 1
  });

  // AI Fusion - Elements
  gsap.fromTo(".diagram-nodes .d-node",
    { y: 30, opacity: 0 },
    { y: 0, opacity: 1, duration: 0.8, stagger: 0.2, ease: "back.out(1.7)",
      scrollTrigger: {
        trigger: "#fusion-intel",
        start: "top 60%"
      }
    }
  );

  gsap.fromTo(".core-node",
    { scale: 0.5, opacity: 0 },
    { scale: 1, opacity: 1, duration: 1, delay: 0.5, ease: "elastic.out(1, 0.5)",
      scrollTrigger: {
        trigger: "#fusion-intel",
        start: "top 60%"
      }
    }
  );

  // 4. Insight Reveal Section
  const insightTl = gsap.timeline({
    scrollTrigger: {
      trigger: ".insight-section",
      start: "top center",
      end: "center center",
      scrub: 1
    }
  });

  insightTl.to(".loading-bar", {
    height: "100%", ease: "none"
  }).to(".final-insight", {
    opacity: 1, ease: "none"
  }, "<");

  // 5. Final CTA Parallax
  gsap.fromTo(".cta-content",
    { scale: 0.9, opacity: 0, y: 50 },
    { scale: 1, opacity: 1, y: 0, duration: 1,
      scrollTrigger: {
        trigger: ".cta-section",
        start: "top 80%"
      }
    }
  );
}
