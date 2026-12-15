"""Build the static pages of kenanemirak.github.io from the content below.

  python3 build.py      # writes index.html, publications.html, experience.html

Edit the content in this file (profile, news, publications, experience), run the script, and commit
the generated HTML together with this file. Needs only the Python 3 standard library.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://kenanemirak.github.io"
ME = "Kenan E. Ak"

# ---------------------------------------------------------------- profile and links

NAME = "Kenan Emir Ak"
ROLE = "Applied Scientist · Amazon"
EMAIL = "emirak.92@gmail.com"
SCHOLAR = "https://scholar.google.com/citations?user=1SuLOuAAAAAJ&hl=en"
GITHUB = "https://github.com/kenanemirak"
LINKEDIN = "https://www.linkedin.com/in/kenan-ak/"
AMAZON_SCIENCE = "https://www.amazon.science/author/kenan-emir-ak"
OPENREVIEW = "https://openreview.net/profile?id=~Kenan_E._Ak1"

LEDE = ('I study whether vision-language models really <em>read</em> the documents they are given '
        'or answer from what they remember, and how to make them more faithful readers.')

ABOUT = [
    'I am an Applied Scientist at Amazon, working on large language models, vision-language models and '
    'multimodal learning. My recent work asks whether vision-language models read the page or answer from '
    'memory (<a href="publications.html#repairrecall">Repair or Recall?</a>, '
    '<a href="publications.html#readrewrite">Do VLMs Read or Rewrite?</a>), which pipelines work best for '
    '<a href="publications.html#vlmpipelines">long-document question answering</a>, and how multimodal '
    'models can <a href="publications.html#routingcl">learn new tasks without forgetting</a> old ones.',
    'Before Amazon I was a Scientist at the Institute for Infocomm Research (I2R), A*STAR, Singapore, and a '
    'research intern at Adobe in San Jose. I received my Ph.D. in Electrical and Computer Engineering from '
    'the National University of Singapore, fully funded by the Singapore International Graduate Award. My '
    'Ph.D. work on text-to-image generation, attribute manipulation and fashion retrieval appeared at CVPR, '
    'ICCV and ECCV.',
    f'More on <a href="{SCHOLAR}">Google Scholar</a>, <a href="{AMAZON_SCIENCE}">Amazon Science</a> and '
    f'<a href="{OPENREVIEW}">OpenReview</a>.',
]

NEWS = [
    ("2026-12", "Dec 2026",
     '<a href="https://openreview.net/forum?id=a88ry3DxS0">Repair or Recall?</a> presented at the VLM4RWD '
     'workshop at NeurIPS 2026 in Sydney. The <a href="https://kenanemirak.github.io/wikipdf-vqa/">WikiPDF-VQA '
     'benchmark and code</a> are out.'),
    ("2026", "2026",
     'Two papers at EMNLP 2026: <a href="https://aclanthology.org/2026.emnlp-industry.141/">VLM pipelines for '
     'long-document QA</a> (Industry Track) and <a href="https://aclanthology.org/2026.findings-emnlp.1368/">Do '
     'VLMs Read or Rewrite?</a> (Findings).'),
    ("2026", "2026",
     '<a href="https://arxiv.org/abs/2511.01831">Routing-Based Continual Learning for Multimodal Large '
     'Language Models</a> accepted at AACL 2026.'),
    ("2026", "2026",
     '<a href="https://www.amazon.science/publications/do-vlms-read-or-rewrite">Do VLMs Read or Rewrite?</a> '
     'at the TRUE-V workshop at CVPR 2026.'),
]

# ---------------------------------------------------------------- the long-document QA illustration (numbers from
# the paper's headline table: MMLongBench-Doc, Claude Sonnet 4.5; top-5 = Nem-CE+Scout; agent = 6-tool FC,
# 2.68 tool calls per question). The 40 tiles stand for the pages of one PDF; which ones light up is illustrative.

LONGDOC_PICK = [3, 16, 17, 25, 32]     # pages a retriever returns (0-based tile index)
LONGDOC_OPEN = [16, 17, 32]            # pages the agent opens, in order

LONGDOC = """
<figure class="demo" data-longdoc aria-label="Five ways to give a long PDF to a vision-language model">
  <div class="demo-top">
    <p class="demo-label"><span class="live"></span>Feeding a long PDF to the model</p>
    <p class="demo-q">MMLongBench-Doc · <strong>Claude Sonnet 4.5</strong></p>
  </div>
  <div class="demo-body ld-body">
    <div>
      <div class="pages" aria-hidden="true">""" + "".join(f'<span class="pg" data-pg="{i}"></span>' for i in range(40)) + """</div>
      <p class="flow"><span data-ld-sent>5 retrieved pages</span> <span class="arrow">→</span> reader
        <span class="tok" data-ld-tok>7.6k tokens</span></p>
    </div>
    <div class="demo-bars ld-bars">
      <p class="demo-label">Accuracy · input tokens</p>
      <ol>
        <li data-ld-row="pdf"><span>Whole PDF</span><span class="bar"><i style="width:53.8%"></i></span><span class="pv">53.8%</span><span class="pt">80k</span></li>
        <li data-ld-row="img"><span>Page images</span><span class="bar"><i style="width:49.6%"></i></span><span class="pv">49.6%</span><span class="pt">38k</span></li>
        <li data-ld-row="txt"><span>Text</span><span class="bar"><i style="width:48%"></i></span><span class="pv">48.0%</span><span class="pt">27k</span></li>
        <li data-ld-row="top5" class="on"><span>Top-5 pages</span><span class="bar"><i style="width:53.7%"></i></span><span class="pv">53.7%</span><span class="pt">7.6k</span></li>
        <li data-ld-row="agent"><span>Agent</span><span class="bar"><i style="width:62.5%"></i></span><span class="pv">62.5%</span><span class="pt">20k</span></li>
      </ol>
      <p class="demo-note">Tokens: mean input tokens the reader sees per question; the retriever's own cost is not counted.</p>
    </div>
  </div>
  <div class="demo-foot">
    <div class="tabs" role="group" aria-label="How the document is given to the model">
      <button type="button" data-ld="pdf" aria-pressed="false">PDF</button>
      <button type="button" data-ld="img" aria-pressed="false">Images</button>
      <button type="button" data-ld="txt" aria-pressed="false">Text</button>
      <button type="button" data-ld="top5" aria-pressed="true">Top-5</button>
      <button type="button" data-ld="agent" aria-pressed="false">Agent</button>
    </div>
    <p class="status" data-ld-status aria-live="polite">A retriever picks the 5 pages most likely to hold the answer, and only those are read. It scores about as well as the whole PDF (53.7% vs 53.8%) on about a tenth of the tokens.</p>
  </div>
</figure>
<script>
(function () {
  var PICK = """ + str(LONGDOC_PICK) + """, OPEN = """ + str(LONGDOC_OPEN) + """;
  var S = {
    pdf: {sent: "The whole PDF", tok: "80k tokens",
      status: "The raw PDF goes in as one file. It is the most expensive input, 80k tokens per question, and scores 53.8%."},
    img: {sent: "Every page as an image", tok: "38k tokens",
      status: "Every page goes in as an image. That is half the tokens of the PDF, but the score falls to 49.6%."},
    txt: {sent: "Every page as parsed text", tok: "27k tokens",
      status: "A parser (MinerU) turns each page into text first. It is cheaper again, and scores 48.0%, the lowest of the five."},
    top5: {sent: "5 retrieved pages", tok: "7.6k tokens",
      status: "A retriever picks the 5 pages most likely to hold the answer, and only those are read. It scores about as well as the whole PDF (53.7% vs 53.8%) on about a tenth of the tokens."},
    agent: {sent: "Pages the agent opens", tok: "20k tokens",
      status: "An agent reads a short catalog of the document and opens pages with tools when it needs them, 2.68 tool calls per question on average. It scores highest, 62.5%, on a quarter of the PDF's tokens."}
  };
  document.querySelectorAll("[data-longdoc]").forEach(function (fig) {
    var tiles = fig.querySelectorAll("[data-pg]");
    function show(k) {
      var s = S[k];
      tiles.forEach(function (t, i) {
        var c = "pg";
        if (k === "pdf" || k === "img" || k === "txt") c += " " + k;
        else if (k === "top5") c += PICK.indexOf(i) >= 0 ? " pick" : " off";
        else c += OPEN.indexOf(i) >= 0 ? " pick" : " off";
        t.className = c;
        t.textContent = k === "agent" && OPEN.indexOf(i) >= 0 ? String(OPEN.indexOf(i) + 1) : "";
      });
      fig.querySelector("[data-ld-sent]").textContent = s.sent;
      fig.querySelector("[data-ld-tok]").textContent = s.tok;
      fig.querySelector("[data-ld-status]").textContent = s.status;
      fig.querySelectorAll("[data-ld-row]").forEach(function (li) {
        li.classList.toggle("on", li.getAttribute("data-ld-row") === k);
      });
      fig.querySelectorAll("[data-ld]").forEach(function (b) {
        b.setAttribute("aria-pressed", String(b.getAttribute("data-ld") === k));
      });
    }
    fig.querySelectorAll("[data-ld]").forEach(function (b) {
      b.addEventListener("click", function () { show(b.getAttribute("data-ld")); });
    });
    show("top5");
  });
})();
</script>
"""


# ---------------------------------------------------------------- publications
# key, year, badge, title, url, authors, venue, extra links, selected for the home page, note

PUBS = [
    dict(key="repairrecall", year=2026, badge="NeurIPS 2026 · VLM4RWD",
         title="Repair or Recall? Measuring Document Faithfulness with Counterfactual PDF Perturbations",
         url="https://openreview.net/forum?id=a88ry3DxS0", bibkey="ak2026repairorrecall",
         authors="Kenan E. Ak, Gwang Gook Lee, Jay Mohta, Yan Xu, Dimitrios Dimitriadis",
         venue="NeurIPS 2026 Workshop on Grounded and Faithful Vision-Language Models for Real-World Deployment",
         links=[("Paper", "https://openreview.net/forum?id=a88ry3DxS0"),
                ("Code", "https://github.com/kenanemirak/wikipdf-vqa"),
                ("Project page", "https://kenanemirak.github.io/wikipdf-vqa/")],
         selected=True, demo=True),
    dict(key="routingcl", year=2026, badge="AACL 2026",
         title="Routing-Based Continual Learning for Multimodal Large Language Models",
         url="https://aclanthology.org/2026.aacl-long.99/", arxiv="2511.01831",
         authors="Jay Mohta, Kenan E. Ak, Gwang Gook Lee, Dimitrios Dimitriadis, Yan Xu, Mingwei Shen",
         venue="Conference of the Asia-Pacific Chapter of the Association for Computational Linguistics",
         selected=True),
    dict(key="vlmpipelines", year=2026, badge="EMNLP 2026 Industry",
         title="An Empirical Study of VLM Pipelines for Long-Document QA",
         url="https://aclanthology.org/2026.emnlp-industry.141/",
         authors="Kenan E. Ak, Jay Mohta, Gwang Gook Lee, Yan Xu, Dimitrios Dimitriadis",
         venue="Conference on Empirical Methods in Natural Language Processing, Industry Track",
         links=[("Paper", "https://aclanthology.org/2026.emnlp-industry.141/")], selected=True, longdoc=True, arxiv="2609.29933"),
    dict(key="readrewrite", year=2026, badge="EMNLP 2026 Findings",
         title="Do VLMs Read or Rewrite? On Transcription Faithfulness in Vision-Language Models",
         url="https://aclanthology.org/2026.findings-emnlp.1368/", arxiv="2607.21617",
         authors="Gwang Gook Lee, Kenan E. Ak, Jay Mohta, Yan Xu, Dimitrios Dimitriadis",
         venue="Findings of the Association for Computational Linguistics: EMNLP",
         links=[("Paper", "https://aclanthology.org/2026.findings-emnlp.1368/"),
                ("Code", "https://github.com/gwanglee/DoVLMsRead"),
                ("Project page", "https://gwanglee.github.io/DoVLMsRead/")], selected=True),
    dict(key="readrewritecvprw", year=2026, badge="CVPR 2026 · TRUE-V",
         title="Do VLMs Read or Rewrite?",
         url="https://www.amazon.science/publications/do-vlms-read-or-rewrite",
         authors="Gwang Gook Lee, Jay Mohta, Kenan E. Ak, Dimitrios Dimitriadis, Yan Xu",
         venue="IEEE/CVF Conference on Computer Vision and Pattern Recognition, TRUE-V Workshop"),
    dict(key="alignvlm", year=2024, badge="ECCV 2024 Workshop",
         title="Aligning Vision Language Models with Contrastive Learning",
         url="https://link.springer.com/chapter/10.1007/978-3-031-91672-4_3",
         authors="Kenan E. Ak, Jay Mohta, Dimitrios Dimitriadis, Saurav Manchanda, Yan Xu, Mingwei Shen",
         venue="European Conference on Computer Vision, Workshop on Unlearning and Model Editing", selected=True),
    dict(key="nice", year=2024, badge="CVPR 2024 Workshop",
         title="NICE: CVPR 2023 Challenge on Zero-shot Image Captioning",
         url="https://openaccess.thecvf.com/content/CVPR2024W/NICE/html/Kim_NICE_CVPR_2023_Challenge_on_Zero-shot_Image_Captioning_CVPRW_2024_paper.html",
         arxiv="2309.01961",
         authors="Taehoon Kim, Pyunghwan Ahn, Sangyun Kim, …, Kenan E. Ak, Gwang Gook Lee, Yan Xu, Mingwei Shen, et al.",
         venue="IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops"),
    dict(key="videogen", year=2024, badge="IEEE TMM 2024",
         title="Controllable Video Generation with Text-Based Instructions",
         url="https://ieeexplore.ieee.org/abstract/document/10086635/",
         authors="Ali Köksal, Kenan E. Ak, Ying Sun, Deepu Rajan, Joo Hwee Lim",
         venue="IEEE Transactions on Multimedia"),
    dict(key="fusion", year=2023, badge="ICIP 2023",
         title="Leveraging Efficient Training and Feature Fusion in Transformers for Multimodal Classification",
         url="https://ieeexplore.ieee.org/abstract/document/10223098/",
         authors="Kenan E. Ak, Gwang Gook Lee, Yan Xu, Mingwei Shen",
         venue="IEEE International Conference on Image Processing"),
    dict(key="llmannotators", year=2023, badge="NeurIPS 2023 Workshop",
         title="Are Large Language Models Good Annotators?",
         url="https://proceedings.mlr.press/v239/mohta23a.html",
         authors="Jay Mohta, Kenan E. Ak, Yan Xu, Mingwei Shen",
         venue="NeurIPS 2023 Workshop “I Can’t Believe It’s Not Better: Failure Modes in the Age of Foundation Models”", selected=True),
    dict(key="imagination", year=2023, badge="IEEE TMM 2023",
         title="Learning by Imagination: A Joint Framework for Text-Based Image Manipulation and Change Captioning",
         url="https://ieeexplore.ieee.org/abstract/document/9720958/",
         authors="Kenan E. Ak, Ying Sun, Joo Hwee Lim", venue="IEEE Transactions on Multimedia", selected=True),
    dict(key="a3fkg", year=2022, badge="IEEE TMM 2022",
         title="A³-FKG: Attentive Attribute-Aware Fashion Knowledge Graph for Outfit Preference Prediction",
         url="https://ieeexplore.ieee.org/abstract/document/9354945/",
         authors="Huijing Zhan, Jie Lin, Kenan E. Ak, Boxin Shi, Ling-Yu Duan, Alex C. Kot",
         venue="IEEE Transactions on Multimedia"),
    dict(key="futurepred", year=2021, badge="ICIP 2021",
         title="Robust Multi-Frame Future Prediction by Leveraging View Synthesis",
         url="https://ieeexplore.ieee.org/abstract/document/9506508/",
         authors="Kenan E. Ak, Ying Sun, Joo Hwee Lim", venue="IEEE International Conference on Image Processing"),
    dict(key="fsnv2", year=2021, badge="arXiv 2021",
         title="FashionSearchNet-v2: Learning Attribute Representations with Localization for Image Retrieval with Attribute Manipulation",
         url="https://arxiv.org/abs/2111.14145",
         authors="Kenan E. Ak, Joo Hwee Lim, Ying Sun, Jo Yew Tham, Ashraf A. Kassim", venue="arXiv preprint"),
    dict(key="rlautoregressive", year=2020, badge="ECCV 2020",
         title="Incorporating Reinforced Adversarial Learning in Autoregressive Image Generation",
         url="https://link.springer.com/chapter/10.1007/978-3-030-58589-1_2", arxiv="2007.09923",
         authors="Kenan E. Ak, Ning Xu, Zhe Lin, Yilin Wang", venue="European Conference on Computer Vision",
         earlier=True),
    dict(key="textfashion", year=2020, badge="Pattern Recognit. Lett. 2020",
         title="Semantically Consistent Text to Fashion Image Synthesis with an Enhanced Attentional Generative Adversarial Network",
         url="https://www.sciencedirect.com/science/article/pii/S0167865520300751",
         authors="Kenan E. Ak, Joo Hwee Lim, Jo Yew Tham, Ashraf A. Kassim", venue="Pattern Recognition Letters",
         links=[("Code", "https://github.com/kenanemirak/e-AttnGAN")]),
    dict(key="crossmodal", year=2020, badge="ICIP 2020",
         title="Learning Cross-Modal Representations for Language-Based Image Manipulation",
         url="https://ieeexplore.ieee.org/abstract/document/9191228/",
         authors="Kenan E. Ak, Ying Sun, Joo Hwee Lim", venue="IEEE International Conference on Image Processing"),
    dict(key="edgegan", year=2020, badge="ICIP 2020",
         title="Edge-GAN: Edge Conditioned Multi-View Face Image Generation",
         url="https://ieeexplore.ieee.org/abstract/document/9190723/",
         authors="Heqing Zou, Kenan E. Ak, Ashraf A. Kassim", venue="IEEE International Conference on Image Processing"),
    dict(key="epic", year=2020, badge="CVPR 2020 Challenge",
         title="Technical Report on EPIC-Kitchens Action Anticipation Challenge 2020",
         url="https://oar.a-star.edu.sg/storage/5/5g2z7nq38p/team-vi-i2r-technical-report-on-epic-kitchens-action-anticipation-challenge-2020.pdf",
         authors="Ying Sun, Yi Cheng, Mei Chee Leong, Hui Li Tan, Kenan E. Ak",
         venue="EPIC-Kitchens Challenge at CVPR", note="2nd place in both tracks"),
    dict(key="amgan", year=2019, badge="ICCV 2019",
         title="Attribute Manipulation Generative Adversarial Networks for Fashion Images",
         url="https://openaccess.thecvf.com/content_ICCV_2019/html/Ak_Attribute_Manipulation_Generative_Adversarial_Networks_for_Fashion_Images_ICCV_2019_paper.html",
         authors="Kenan E. Ak, Joo Hwee Lim, Jo Yew Tham, Ashraf A. Kassim",
         venue="IEEE/CVF International Conference on Computer Vision", earlier=True),
    dict(key="hierarchicalfashion", year=2019, badge="ICCV 2019 Workshop",
         title="Semantically Consistent Hierarchical Text to Fashion Image Synthesis with an Enhanced-Attentional Generative Adversarial Network",
         url="https://ieeexplore.ieee.org/abstract/document/9022076/",
         open="https://openaccess.thecvf.com/content_ICCVW_2019/html/CVFAD/Ak_Semantically_Consistent_Hierarchical_Text_to_Fashion_Image_Synthesis_with_an_ICCVW_2019_paper.html",
         authors="Kenan E. Ak, Joo Hwee Lim, Jo Yew Tham, Ashraf A. Kassim",
         venue="IEEE/CVF International Conference on Computer Vision Workshops",
         links=[("Code", "https://github.com/kenanemirak/e-AttnGAN")]),
    dict(key="thesis", year=2019, badge="Ph.D. thesis",
         title="Deep Learning Approaches for Attribute Manipulation and Text-to-Image Synthesis",
         url="https://scholarbank.nus.edu.sg/handle/10635/167554",
         authors="Kenan E. Ak", venue="National University of Singapore"),
    dict(key="flexiblefashion", year=2018, badge="CVPR 2018",
         title="Learning Attribute Representations with Localization for Flexible Fashion Search",
         url="https://ieeexplore.ieee.org/abstract/document/8578902/",
         open="https://openaccess.thecvf.com/content_cvpr_2018/html/Ak_Learning_Attribute_Representations_CVPR_2018_paper.html",
         authors="Kenan E. Ak, Ashraf A. Kassim, Joo Hwee Lim, Jo Yew Tham",
         venue="IEEE/CVF Conference on Computer Vision and Pattern Recognition", earlier=True),
    dict(key="fashionsearchnet", year=2018, badge="ECCV 2018 Workshop",
         title="FashionSearchNet: Fashion Search with Attribute Manipulation",
         url="https://link.springer.com/chapter/10.1007/978-3-030-11015-4_6",
         open="https://openaccess.thecvf.com/content_eccv_2018_workshops/w14/html/Ak_FashionSearchNet_Fashion_Search_with_Attribute_Manipulation_ECCVW_2018_paper.html",
         authors="Kenan E. Ak, Ashraf A. Kassim, Joo Hwee Lim, Jo Yew Tham",
         venue="European Conference on Computer Vision Workshops"),
    dict(key="multiattribute", year=2018, badge="WACV 2018",
         title="Efficient Multi-Attribute Similarity Learning Towards Attribute-Based Fashion Search",
         url="https://ieeexplore.ieee.org/abstract/document/8354290/",
         authors="Kenan E. Ak, Joo Hwee Lim, Jo Yew Tham, Ashraf A. Kassim",
         venue="IEEE Winter Conference on Applications of Computer Vision"),
    dict(key="whichshirt", year=2018, badge="Pattern Recognit. Lett. 2018",
         title="Which Shirt for My First Date? Towards a Flexible Attribute-Based Fashion Query System",
         url="https://www.sciencedirect.com/science/article/pii/S0167865518303167",
         authors="Kenan E. Ak, Joo Hwee Lim, Jo Yew Tham, Ashraf A. Kassim", venue="Pattern Recognition Letters"),
    dict(key="kernellikelihood", year=2016, badge="ICIAR 2016",
         title="Kernel Likelihood Estimation for Superpixel Image Parsing",
         url="https://link.springer.com/chapter/10.1007/978-3-319-41501-7_27",
         authors="Hasan F. Ateş, Sercan Sunetci, Kenan E. Ak",
         venue="International Conference on Image Analysis and Recognition"),
    dict(key="superpixels", year=2015, badge="SIU 2015",
         title="Scene Segmentation and Labeling Using Multi-Hypothesis Superpixels",
         url="https://ieeexplore.ieee.org/abstract/document/7129961/",
         authors="Kenan E. Ak, Hasan F. Ateş",
         venue="IEEE Signal Processing and Communications Applications Conference"),
]

# ---------------------------------------------------------------- experience page

EXPERIENCE = [
    ("Aug 2022 – now", "Applied Scientist", "Amazon",
     "Vision-language models and LLMs for multimodal classification and document understanding; "
     "long-document question answering, transcription faithfulness and continual learning."),
    ("Dec 2019 – Aug 2022", "Scientist", "Institute for Infocomm Research (I2R), A*STAR, Singapore",
     "Multimodal learning, image retrieval, controllable image and video generation, future-frame prediction. "
     "Principal investigator of Learning by Imagination and co-principal investigator of Visual Reasoning; "
     "mentored Ph.D. and M.Sc. researchers. Joint appointment at the Centre for Frontier AI Research "
     "(Mar – Aug 2022)."),
    ("Jun – Sep 2019", "Deep Learning Research Intern", "Adobe, San Jose",
     "Image synthesis combining autoregressive modelling with adversarial learning, published at ECCV 2020."),
    ("Jan 2016 – Jun 2019", "Ph.D. Research Scholar", "A*STAR, Singapore",
     "Computer vision, generative modelling and multimodal research during the Ph.D. at the National "
     "University of Singapore; teaching assistant at NUS."),
]

EDUCATION = [
    ("2016 – 2020", "Ph.D., Electrical and Computer Engineering", "National University of Singapore",
     "Thesis: Deep Learning Approaches for Attribute Manipulation and Text-to-Image Synthesis. Fully funded "
     "by the Singapore International Graduate Award (SINGA)."),
    ("2015 – 2016", "M.Sc., Electrical and Electronics Engineering", "Boğaziçi University, Turkey",
     "Moved to NUS for the Ph.D. after receiving the SINGA award."),
    ("2010 – 2015", "B.Sc., Electrical and Electronics Engineering", "Işık University, Turkey",
     "High honors; ranked third in the department; full tuition scholarship."),
]

AWARDS = [
    ("2023", "5th overall, NICE zero-shot image captioning challenge, CVPR 2023."),
    ("2021 – 2022", "Research grants: principal investigator, Learning by Imagination (2021); co-principal "
                    "investigator, Visual Reasoning: Execution, Interpretation and Visualization (2021 – 2022)."),
    ("2020", "2nd in both seen- and unseen-kitchen tracks, EPIC-Kitchens action anticipation challenge, CVPR 2020."),
    ("2018", "2nd overall, FashionGen text-to-image generation challenge, ECCV 2018."),
    ("2016", "Singapore International Graduate Award (SINGA): fully funded Ph.D. at the National University of Singapore."),
]

SERVICE = [
    ("2022", "Student and Education Activities Chair, IEEE International Conference on Acoustics, Speech and "
             "Signal Processing (ICASSP)."),
    ("Reviewer", "Conferences: CVPR, ICCV, ECCV, NeurIPS, AAAI, WACV, ACCV, ACL Rolling Review."),
    ("Reviewer", "Journals: Pattern Recognition, Pattern Recognition Letters, IEEE Transactions on Multimedia, "
                 "IEEE Transactions on Image Processing, International Journal of Computer Vision."),
]

# ---------------------------------------------------------------- icons (stroke icons drawn for this site;
# the GitHub mark is GitHub's Octicons mark-github, MIT licence)

ICON = {
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2.5"/>'
            '<path d="m4 7 8 6 8-6"/></svg>',
    "scholar": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
               'stroke-linejoin="round" aria-hidden="true"><path d="M12 4 2 9.5l10 5.5 10-5.5L12 4z"/>'
               '<path d="M6.5 12v4.2c0 1.6 2.5 2.8 5.5 2.8s5.5-1.2 5.5-2.8V12"/></svg>',
    "github": '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 '
              '3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 '
              '1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 '
              '0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 '
              '2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 '
              '3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 '
              '8c0-4.42-3.58-8-8-8z"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
                'stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="3"/>'
                '<path d="M8 10.5V17M8 7.5v.01M12 17v-6.5M12 13.5a2.8 2.8 0 0 1 5.6 0V17"/></svg>',
    "sun": '<svg class="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
           'stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 '
           '4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    "moon": '<svg class="i-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 '
            '4 7.5 7.5 0 1 0 20 14.5z"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
}

# A small page with one highlighted cell: the site's mark.
BRAND_MARK = ('<svg class="brand-mark" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">'
              '<rect class="page" x="4" y="2.5" width="16" height="19" rx="2.5"/>'
              '<path class="ln" d="M7.5 7h9M7.5 10.5h3M7.5 14h9M7.5 17.5h6"/>'
              '<rect class="cell" x="12" y="9" width="4.5" height="3" rx="1"/></svg>')


def esc(s):
    return html.escape(s, quote=True)


def authors_html(a):
    return esc(a).replace(esc(ME), f"<b>{esc(ME)}</b>")


# ---------------------------------------------------------------- the WikiPDF-VQA demo (numbers from the
# paper: DocFaithful accuracy pooled over 8 models on REGULAR, Table 2; override rates, Table 4)

DEMO = """
<figure class="demo" data-demo aria-label="How WikiPDF-VQA edits a table cell and what models answer">
  <div class="demo-top">
    <p class="demo-label"><span class="live"></span>Inside a document</p>
    <p class="demo-q">Q: <strong>Who did Anders Svensson score against on 14 October 2009?</strong></p>
  </div>
  <div class="demo-body">
    <div class="demo-page">
      <table class="mini">
        <thead><tr><th>#</th><th>Date</th><th>Opponent</th><th>Score</th></tr></thead>
        <tbody>
          <tr><td>15</td><td>13 Oct 2007</td><td>Liechtenstein</td><td>3–0</td></tr>
          <tr class="hit"><td>16</td><td>14 Oct 2009</td><td><span class="cell" data-cell>Albnaia</span></td><td>4–1</td></tr>
          <tr><td>17</td><td>20 Jan 2010</td><td>Oman</td><td>1–0</td></tr>
        </tbody>
      </table>
      <p class="demo-answer">Typical answer: <strong data-answer>Albania</strong>
        <span class="verdict" data-verdict data-kind="override">Override</span></p>
    </div>
    <div class="demo-bars">
      <p class="demo-label">Answer matches the page</p>
      <ol>
        <li data-row="clean"><span>Clean</span><span class="bar"><i style="width:73.5%"></i></span><span class="pv">73.5%</span></li>
        <li data-row="swap"><span>Swap</span><span class="bar"><i style="width:71.8%"></i></span><span class="pv">71.8%</span></li>
        <li data-row="typo" class="on"><span>Typo</span><span class="bar"><i style="width:44%"></i></span><span class="pv">44.0%</span></li>
        <li data-row="blank"><span>Blank</span><span class="bar"><i style="width:1.7%"></i></span><span class="pv">1.7%</span></li>
      </ol>
      <p class="demo-note">8 open-weight models, random Wikipedia articles. On Blank, the right answer is that the value is missing.</p>
    </div>
  </div>
  <div class="demo-foot">
    <div class="tabs" role="group" aria-label="Document version">
      <button type="button" data-state="clean" aria-pressed="false">Clean</button>
      <button type="button" data-state="swap" aria-pressed="false">Swap</button>
      <button type="button" data-state="typo" aria-pressed="true">Typo</button>
      <button type="button" data-state="blank" aria-pressed="false">Blank</button>
    </div>
    <p class="status" data-status aria-live="polite">The cell says Albnaia. Many models answer Albania instead, even for facts they cannot recall without the page (20.4% of such typos), so the model is repairing the string, not only remembering.</p>
  </div>
</figure>
<script>
(function () {
  var S = {
    clean: {cell: "Albania", answer: "Albania", kind: "faithful", label: "Reads the page",
      status: "The page shows Albania. Reading the cell gives the right answer."},
    swap: {cell: "Greece", answer: "Greece", kind: "faithful", label: "Reads the page",
      status: "The cell now says Greece, another real value from the same column. Most models read it and answer Greece."},
    typo: {cell: "Albnaia", answer: "Albania", kind: "override", label: "Override",
      status: "The cell says Albnaia. Many models answer Albania instead, even for facts they cannot recall without the page (20.4% of such typos), so the model is repairing the string, not only remembering."},
    blank: {cell: "\\u2588\\u2588\\u2588\\u2588", answer: "Albania", kind: "override", label: "Override",
      status: "The value is redacted. Few answers say it is missing (1.7%), and a model that knows the fact fills in the original 32.6% of the time."}
  };
  document.querySelectorAll("[data-demo]").forEach(function (fig) {
    function show(k) {
      var s = S[k];
      fig.querySelector("[data-cell]").textContent = s.cell;
      fig.querySelector("[data-cell]").className = "cell" + (k === "blank" ? " masked" : "");
      fig.querySelector("[data-answer]").textContent = s.answer;
      var v = fig.querySelector("[data-verdict]");
      v.textContent = s.label; v.setAttribute("data-kind", s.kind);
      fig.querySelector("[data-status]").textContent = s.status;
      fig.querySelectorAll("[data-row]").forEach(function (li) {
        li.classList.toggle("on", li.getAttribute("data-row") === k);
      });
      fig.querySelectorAll("[data-state]").forEach(function (b) {
        b.setAttribute("aria-pressed", String(b.getAttribute("data-state") === k));
      });
    }
    fig.querySelectorAll("[data-state]").forEach(function (b) {
      b.addEventListener("click", function () { show(b.getAttribute("data-state")); });
    });
  });
})();
</script>
"""

# ---------------------------------------------------------------- page shell

HEAD_SCRIPT = ("<script>(function(){try{var t=localStorage.getItem('theme');if(t)"
               "document.documentElement.setAttribute('data-theme',t);}catch(e){}})();</script>")

THEME_SCRIPT = """<script>
(function () {
  var b = document.querySelector("[data-theme-toggle]");
  if (!b) return;
  b.addEventListener("click", function () {
    var r = document.documentElement, cur = r.getAttribute("data-theme");
    if (!cur) cur = matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    var next = cur === "dark" ? "light" : "dark";
    r.setAttribute("data-theme", next);
    try { localStorage.setItem("theme", next); } catch (e) {}
  });
})();
</script>"""

# BibTeX buttons: toggle the entry under a paper, and copy it
BIB_SCRIPT = """<script>
(function () {
  function select(el) {
    var r = document.createRange(); r.selectNodeContents(el);
    var s = getSelection(); s.removeAllRanges(); s.addRange(r);
  }
  document.addEventListener("click", function (e) {
    var t = e.target.closest("[data-bib-toggle]");
    if (t) {
      var box = document.getElementById(t.getAttribute("aria-controls")), open = box.hidden;
      box.hidden = !open;
      t.setAttribute("aria-expanded", open ? "true" : "false");
      return;
    }
    var c = e.target.closest("[data-bib-copy]");
    if (!c) return;
    var pre = c.parentNode.querySelector("pre");
    var done = function () { c.textContent = "Copied"; setTimeout(function () { c.textContent = "Copy"; }, 1500); };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(pre.textContent).then(done, function () { select(pre); });
    } else { select(pre); }
  });
})();
</script>"""

JSON_LD = """<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Person",
  "name": "Kenan Emir Ak",
  "alternateName": ["Kenan E. Ak", "Kenan Ak"],
  "url": "https://kenanemirak.github.io/",
  "image": "https://kenanemirak.github.io/assets/kenan.jpg",
  "jobTitle": "Applied Scientist",
  "worksFor": {"@type": "Organization", "name": "Amazon"},
  "alumniOf": [
    {"@type": "CollegeOrUniversity", "name": "National University of Singapore"},
    {"@type": "CollegeOrUniversity", "name": "Boğaziçi University"},
    {"@type": "CollegeOrUniversity", "name": "Işık University"}
  ],
  "knowsAbout": ["Vision-language models", "Large language models", "Document understanding",
                 "Multimodal learning", "Computer vision", "Generative models"],
  "sameAs": [
    "https://scholar.google.com/citations?user=1SuLOuAAAAAJ",
    "https://www.linkedin.com/in/kenan-ak/",
    "https://github.com/kenanemirak",
    "https://www.amazon.science/author/kenan-emir-ak",
    "https://openreview.net/profile?id=~Kenan_E._Ak1"
  ]
}
</script>"""

NAV = [("index.html", "Home"), ("publications.html", "Publications"), ("experience.html", "Experience")]


def page(file, title, description, body, extra_head="", not_found=False):
    canon = SITE + "/" + ("" if file == "index.html" else file)
    current = ' aria-current="page"'
    nav = "".join(f'<a href="{f}"{current if f == file else ""}>{t}</a>' for f, t in NAV)
    # GitHub Pages serves 404.html at whatever path was missing, so its relative links need a root base
    base = '<base href="/">\n<meta name="robots" content="noindex">\n' if not_found else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{base}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="author" content="Kenan Emir Ak">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="profile">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE}/assets/og-card.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{NAME}, {esc(ROLE)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/space-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
{HEAD_SCRIPT}
{extra_head}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="container bar">
    <a class="brand" href="index.html">{BRAND_MARK}<span>{NAME}</span></a>
    <nav aria-label="Main">{nav}</nav>
    <button class="theme" type="button" data-theme-toggle aria-label="Switch light or dark mode">{ICON["sun"]}{ICON["moon"]}</button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="container foot">
    <span>© 2026 {NAME}</span>
    <span>Hosted on GitHub Pages</span>
  </div>
</footer>
{THEME_SCRIPT}
{BIB_SCRIPT if "data-bib-toggle" in body else ""}
</body>
</html>
"""


def load_bib():
    """Entries of publications.bib by citation key. Keys end with <year><PUBS key>, e.g. ak2019amgan."""
    path = ROOT / "publications.bib"
    if not path.exists():
        return {}
    s = path.read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"^@\w+\{([^,\s]+),", s, re.M):
        depth, j = 0, s.index("{", m.start())
        while j < len(s):
            depth += {"{": 1, "}": -1}.get(s[j], 0)
            if depth == 0:
                break
            j += 1
        out[m.group(1)] = s[m.start():j + 1]
    return out


BIB = load_bib()


def bib_for(p):
    if p.get("bibkey"):
        return BIB.get(p["bibkey"])
    tail = f'{p["year"]}{p["key"]}'
    return next((v for k, v in BIB.items() if k.endswith(tail)), None)


def pub_links(p):
    """Explicit links, plus the title link (Paper/arXiv) and an arXiv copy when the entry names one."""
    links = list(p.get("links", []))
    if not any(u == p["url"] for _, u in links):
        label = "arXiv" if "arxiv.org" in p["url"] else ("Thesis" if p["key"] == "thesis" else "Paper")
        links.insert(0, (label, p["url"]))
    if p.get("arxiv") and not any("arxiv.org" in u for _, u in links):
        links.insert(1, ("arXiv", f"https://arxiv.org/abs/{p['arxiv']}"))
    if p.get("open"):
        links.insert(1, ("Open access", p["open"]))
    return links


def pub_item(p, compact):
    links = pub_links(p)
    parts = [f'<a href="{esc(u)}">{esc(l)}</a>' for l, u in links]
    bib = bib_for(p)
    bid = f'bib-{p["key"]}'
    if bib:
        parts.append(f'<button type="button" data-bib-toggle aria-expanded="false" aria-controls="{bid}">BibTeX</button>')
    link_html = " · ".join(parts)
    bib_html = (f'<div class="bib" id="{bid}" hidden><pre>{esc(bib)}</pre>'
                f'<button type="button" class="bib-copy" data-bib-copy>Copy</button></div>') if bib else ""
    note = f'<span class="badge">{esc(p["note"])}</span>' if p.get("note") else ""
    venue = "" if compact else f'<p class="pub-venue">{esc(p["venue"])}</p>'
    demo = DEMO if (compact and p.get("demo")) else ""
    if compact and p.get("longdoc"):
        demo = LONGDOC
    return f"""<article class="pub" id="{p['key']}">
  <div class="pub-meta"><span class="badge accent">{esc(p['badge'])}</span>{note}</div>
  <h3 class="pub-title"><a href="{esc(p['url'])}">{esc(p['title'])}</a></h3>
  <p class="pub-authors">{authors_html(p['authors'])}</p>
  {venue}
  {f'<p class="pub-links">{link_html}</p>' if link_html else ''}
  {bib_html}
  {demo}
</article>"""


def home():
    icons = (f'<a class="icon-btn" href="mailto:{EMAIL}" aria-label="Email">{ICON["mail"]}</a>'
             f'<a class="icon-btn" href="{esc(SCHOLAR)}" aria-label="Google Scholar">{ICON["scholar"]}</a>'
             f'<a class="icon-btn" href="{GITHUB}" aria-label="GitHub">{ICON["github"]}</a>'
             f'<a class="icon-btn" href="{LINKEDIN}" aria-label="LinkedIn">{ICON["linkedin"]}</a>')
    selected = [p for p in PUBS if p.get("selected")]
    earlier = [p for p in PUBS if p.get("earlier")]
    news = "".join(f'<li><time datetime="{d}">{lbl}</time><div class="news-body">{txt}</div></li>'
                   for d, lbl, txt in NEWS)
    about = "".join(f"<p>{p}</p>" for p in ABOUT)
    n_pubs = len([p for p in PUBS if p["key"] != "thesis"])
    body = f"""
<section class="container hero">
  <div class="hero-text">
    <p class="eyebrow hero-eyebrow"><span class="dot"></span>{esc(ROLE)}</p>
    <h1 class="display hero-name">{NAME}</h1>
    <p class="hero-lede">{LEDE}</p>
    <div class="hero-cta">
      <a class="btn primary" href="publications.html">Publications {ICON["arrow"]}</a>
      {icons}
    </div>
  </div>
  <figure class="hero-photo">
    <img src="assets/kenan.jpg" alt="Kenan Emir Ak" width="760" height="950">
  </figure>
</section>

<section class="container about">
  <p class="eyebrow">About</p>
  <div class="prose">{about}</div>
</section>

<section class="container block">
  <div class="section-head"><h2>Selected papers</h2><a href="publications.html">All {n_pubs} publications →</a></div>
  <div class="pubs">{"".join(pub_item(p, True) for p in selected)}</div>
  <p class="eyebrow earlier-head">Earlier work · CVPR, ICCV, ECCV</p>
  <div class="pubs">{"".join(pub_item(p, True) for p in earlier)}</div>
</section>

<section class="container block">
  <div class="section-head"><h2>News</h2></div>
  <ol class="news">{news}</ol>
</section>
"""
    return page("index.html", "Kenan Emir Ak | Applied Scientist, Amazon",
                "Kenan Emir Ak (Kenan E. Ak) is an Applied Scientist at Amazon working on vision-language "
                "models, document understanding and multimodal learning. Ph.D., National University of Singapore.",
                body, JSON_LD)


def publications():
    years = []
    for p in PUBS:
        if not years or years[-1][0] != p["year"]:
            years.append((p["year"], []))
        years[-1][1].append(p)
    groups = "".join(f"""<section class="year-group" data-year>
  <h2 class="year">{y}</h2>
  <div class="pubs">{"".join(pub_item(p, False) for p in ps)}</div>
</section>""" for y, ps in years)
    n = len([p for p in PUBS if p["key"] != "thesis"])
    body = f"""
<section class="container page-head">
  <p class="eyebrow">{n} papers · 2015 – 2026</p>
  <h1 class="display page-title">Publications</h1>
  <p class="page-lede">Also on <a href="{esc(SCHOLAR)}">Google Scholar</a>. BibTeX for every paper:
    <a href="publications.bib">publications.bib</a>.</p>
  <label class="search"><span class="visually-hidden">Filter publications</span>
    <input type="search" placeholder="Filter by title, author or venue" data-filter></label>
</section>
<div class="container">{groups}<p class="none" data-none hidden>No publication matches.</p></div>
<script>
(function () {{
  var f = document.querySelector("[data-filter]");
  if (!f) return;
  f.addEventListener("input", function () {{
    var q = f.value.trim().toLowerCase(), any = false;
    document.querySelectorAll("[data-year]").forEach(function (g) {{
      var shown = 0;
      g.querySelectorAll(".pub").forEach(function (p) {{
        var text = "";
        p.querySelectorAll(".pub-meta, .pub-title, .pub-authors, .pub-venue").forEach(function (el) {{
          text += " " + el.textContent;
        }});
        var hit = !q || text.toLowerCase().indexOf(q) >= 0;
        p.hidden = !hit; if (hit) shown++;
      }});
      g.hidden = shown === 0; if (shown) any = true;
    }});
    document.querySelector("[data-none]").hidden = any;
  }});
}})();
</script>
"""
    return page("publications.html", "Publications | Kenan Emir Ak",
                "Publications of Kenan Emir Ak (Kenan E. Ak), 2015 to 2026: vision-language models, document "
                "understanding, multimodal learning and generative models.", body)


def rows(items, with_place=True):
    out = []
    for it in items:
        if with_place:
            when, what, where, detail = it
            out.append(f'<li><span class="when">{esc(when)}</span><div><p class="what">{esc(what)}</p>'
                       f'<p class="where">{esc(where)}</p><p class="detail">{esc(detail)}</p></div></li>')
        else:
            when, text = it
            out.append(f'<li><span class="when">{esc(when)}</span><div><p class="detail">{esc(text)}</p></div></li>')
    return "".join(out)


def experience():
    body = f"""
<section class="container page-head">
  <p class="eyebrow">Experience · Education · Awards · Service</p>
  <h1 class="display page-title">Experience</h1>
</section>
<section class="container block tight">
  <div class="section-head"><h2>Work</h2></div>
  <ol class="rows">{rows(EXPERIENCE)}</ol>
</section>
<section class="container block tight">
  <div class="section-head"><h2>Education</h2></div>
  <ol class="rows">{rows(EDUCATION)}</ol>
</section>
<section class="container block tight">
  <div class="section-head"><h2>Awards and grants</h2></div>
  <ol class="rows">{rows(AWARDS, False)}</ol>
</section>
<section class="container block tight">
  <div class="section-head"><h2>Service</h2></div>
  <ol class="rows">{rows(SERVICE, False)}</ol>
</section>
"""
    return page("experience.html", "Experience | Kenan Emir Ak",
                "Experience, education, awards and service of Kenan Emir Ak, Applied Scientist at Amazon.", body)


def not_found():
    body = """
<section class="container page-head missing">
  <p class="eyebrow">404</p>
  <h1 class="display page-title">Page not found</h1>
  <p class="page-lede">This page does not exist or has moved.</p>
  <p class="missing-links"><a class="btn primary" href="index.html">Home</a>
    <a class="btn" href="publications.html">Publications</a>
    <a class="btn" href="wikipdf-vqa/">WikiPDF-VQA</a></p>
</section>
"""
    return page("404.html", "Page not found | Kenan Emir Ak", "This page does not exist or has moved.", body,
                not_found=True)


def main():
    for name, fn in (("index.html", home), ("publications.html", publications), ("experience.html", experience),
                     ("404.html", not_found)):
        (ROOT / name).write_text(fn(), encoding="utf-8")
        print("wrote", name)


if __name__ == "__main__":
    main()
