function myDrop(){
    document.getElementById("myDropdown").classList.toggle("show")
}
function toggleSignUp() {
  document.getElementById("signupMenu").classList.toggle("show");
}

//signup form scroll
document.addEventListener("DOMContentLoaded", function() {
  const sigform = document.getElementById('sigform');
  const scrollIndicator = document.querySelector('.scroll-indicator');

  let isScrolling;
  let isHovering = false;

  sigform.addEventListener('mouseenter', function() {
      isHovering = true;
      scrollIndicator.style.opacity = '1';
  });

  sigform.addEventListener('mouseleave', function() {
      isHovering = false;
      scrollIndicator.style.opacity = '0';
  });

  sigform.addEventListener('scroll', function() {
      scrollIndicator.style.opacity = '0';
      window.clearTimeout(isScrolling);

      isScrolling = setTimeout(function() {
          if (!isHovering) {
              scrollIndicator.style.opacity = '1';
          }
      }, 200);
  });
});

window.onclick = function(event) {
    if (!event.target.matches('.dropbtn')) {
      var dropdowns = document.getElementsByClassName("dropdown-content");
      var i;
      for (i = 0; i < dropdowns.length; i++) {
        var openDropdown = dropdowns[i];
        if (openDropdown.classList.contains('show')) {
          openDropdown.classList.remove('show');
        }
      }
    }
  }

  // Slider Functionality
const heroSlider = document.querySelector("[data-hero-slider]");
const heroSliderItems = document.querySelectorAll("[data-hero-slider-item]");
const heroSliderPrevBtn = document.querySelector("[data-prev-btn]");
const heroSliderNextBtn = document.querySelector("[data-next-btn]");

let currentSlidePos = 0;
let lastActiveSliderItem = heroSliderItems[0];

// Update the current slide position
const updateSliderPos = function () {
  lastActiveSliderItem.classList.remove("active");
  heroSliderItems[currentSlidePos].classList.add("active");
  lastActiveSliderItem = heroSliderItems[currentSlidePos];
}

// Slide to the next item
const slideNext = function () {
  currentSlidePos = (currentSlidePos >= heroSliderItems.length - 1) ? 0 : currentSlidePos + 1;
  updateSliderPos();
}

// Slide to the previous item
const slidePrev = function () {
  currentSlidePos = (currentSlidePos <= 0) ? heroSliderItems.length - 1 : currentSlidePos - 1;
  updateSliderPos();
}

// Add event listeners for the slider buttons
heroSliderNextBtn.addEventListener("click", slideNext);
heroSliderPrevBtn.addEventListener("click", slidePrev);

// Automatic Sliding Feature
let autoSlideInterval;

// Start the auto slider
const autoSlide = function () {
  autoSlideInterval = setInterval(slideNext, 7000);  // Slide every 7 seconds
}

// Stop auto sliding when user interacts
const stopAutoSlide = function () {
  clearInterval(autoSlideInterval);
}

// Resume auto sliding when interaction stops
const resumeAutoSlide = function () {
  autoSlide();
}

// Add event listeners for interaction (hover) to pause/resume auto-slide
[heroSliderNextBtn, heroSliderPrevBtn].forEach(btn => {
  btn.addEventListener("mouseover", stopAutoSlide);
  btn.addEventListener("mouseout", resumeAutoSlide);
});

// Start the auto-slide on window load
window.addEventListener("load", autoSlide);

// Touch Support for Mobile Devices (Swipe gestures)
let touchStartX = 0;
let touchEndX = 0;

heroSlider.addEventListener("touchstart", function (event) {
  touchStartX = event.changedTouches[0].screenX;
});

heroSlider.addEventListener("touchend", function (event) {
  touchEndX = event.changedTouches[0].screenX;
  handleSwipeGesture();
});

const handleSwipeGesture = function () {
  if (touchEndX < touchStartX) {
    slideNext();  // Swipe left -> Next slide
  }
  if (touchEndX > touchStartX) {
    slidePrev();  // Swipe right -> Previous slide
  }
}

// Parallax Effect
const parallaxItems = document.querySelectorAll("[data-parallax-item]");

window.addEventListener("mousemove", function (event) {
  const x = (event.clientX / window.innerWidth * 10) - 5;
  const y = (event.clientY / window.innerHeight * 10) - 5;

  parallaxItems.forEach(item => {
    const parallaxSpeed = Number(item.dataset.parallaxSpeed);
    const translateX = x * -parallaxSpeed;
    const translateY = y * -parallaxSpeed;

    item.style.transform = `translate3d(${translateX}px, ${translateY}px, 0px)`;
  });
});


/**
 * HEADER & BACK TOP BTN
 */

const header = document.querySelector("[data-header]");
const backTopBtn = document.querySelector("[data-back-top-btn]");

let lastScrollPos = 0;

const hideHeader = function () {
  const isScrollBottom = lastScrollPos < window.scrollY;
  if (isScrollBottom) {
    header.classList.add("hide");
  } else {
    header.classList.remove("hide");
  }

  lastScrollPos = window.scrollY;
}

window.addEventListener("scroll", function () {
  if (window.scrollY >= 50) {
    header.classList.add("active");
    backTopBtn.classList.add("active");
    hideHeader();
  } else {
    header.classList.remove("active");
    backTopBtn.classList.remove("active");
  }
});

const icon = document.querySelector('.icon');
const menu = document.querySelector('.menu');
const span = document.querySelector('.span');

function toggleNavbar() {
    menu.classList.toggle('active');
    icon.classList.toggle('active');
}

// Toggle navigation bar for mobile view
document.querySelector('.toggle-btn').addEventListener('click', function () {
    toggleNavbar();
});

// Add event listeners to submenu to handle hover on desktop
document.querySelectorAll('.submenu-wrapper').forEach(item => {
    item.addEventListener('mouseenter', function () {
        const submenu = item.querySelector('.submenu');
        submenu.style.display = 'block';
    });

    item.addEventListener('mouseleave', function () {
        const submenu = item.querySelector('.submenu');
        submenu.style.display = 'none';
    });
});

//Scrolling for dishes
function scrollLeft() {
  const container = document.querySelector('.dish-cont');
  const scrollAmount = 100; // Amount to scroll with each click (adjust if needed)
  
  if (container.scrollLeft > 0) {
      container.scrollBy({ left: -scrollAmount, behavior: 'smooth' });
  }
}

// Function to scroll right
function scrollRight() {
  const container = document.querySelector('.dish-cont');
  const maxScrollLeft = container.scrollWidth - container.clientWidth;
  const scrollAmount = 100; // Amount to scroll with each click (adjust if needed)
  
  if (container.scrollLeft < maxScrollLeft) {
      container.scrollBy({ left: scrollAmount, behavior: 'smooth' });
  }
}

function showSidebar(){
  const sidebar = document.querySelector('.sidebar')
  sidebar.style.display = 'flex'
}

function hideSidebar(){
  const sidebar = document.querySelector('.sidebar')
  sidebar.style.display = 'none'
}





function handleClick(event) { 
  const sidebar = document.querySelector('.sidebar');
  if (sidebar.style.display !== 'none') { 

    


    // Determine the position of the click 
    const clickX = event.clientX; 
    //const clickY = event.clientY;
    //const threshold = window.innerwidth * 2/3; 
    const sidebarRect = sidebar.getBoundingClientRect();

    
      if (clickX <= sidebarRect.left){
        hideSidebar();
      } 
     
  }
}

document.addEventListener("click", handleClick);