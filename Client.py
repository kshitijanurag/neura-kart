from droidrun.agent.droid import DroidAgent
from droidrun.agent.utils.llm_picker import load_llm
from droidrun.config_manager import (
    DroidrunConfig,
    AgentConfig,
    ManagerConfig,
    ExecutorConfig,
)
from LLMClient import LLMClient
from logger import create_logger
from ProductInfo import ProductInfo
from typing import List

logger = create_logger()


class AutonomousAgent:
    def __init__(self, provider="GoogleGenAI", model="gemini-2.5-flash"):
        llm_client = LLMClient(provider=provider, model=model)
        llm = load_llm(
            provider_name=llm_client.provider,
            model=llm_client.model,
            api_key=llm_client.api_key,
        )

        config = DroidrunConfig(
            agent=AgentConfig(
                reasoning=False,
                executor=ExecutorConfig(vision=True),
                manager=ManagerConfig(vision=True),
            )
        )

        self.llm = llm
        self.config = config
        self.logger = logger

    async def add_to_cart(self, link: str) -> bool:
        goal = f"Open the product link {link} and add it to the cart."

        try:
            agent = DroidAgent(goal=goal, config=self.config, llms=self.llm)
            result = await agent.run()

            if result.success:
                self.logger.info(f"Successfully added product {link} to cart.")
            return result.success

        except Exception as exception:
            self.logger.error(
                f"Encountered an exception while executing task: {exception}"
            )

    async def checkout(self, order_items):
        prompt_lines = [
            "Follow these steps exactly:",
            "1. Open the product link.",
            "2. Set the correct quantity.",
            "3. Find and click the 'Buy Now' button.",
            "Products to order:",
        ]

        for idx, item in enumerate(order_items, start=1):
            prompt_lines.extend(
                [
                    f"{idx}. Product:",
                    f"   Link: {item['link']}",
                    f"   Quantity: {item['quantity']}",
                    "",
                ]
            )

        goal = "\n".join(prompt_lines)
        try:
            agent = DroidAgent(goal=goal, config=self.config, llms=self.llm)
            result = await agent.run()

            if result.success:
                self.logger.info(f"Successfully checkout.")
            return result.success

        except Exception as exception:
            self.logger.error(
                f"Encountered an exception while executing task: {exception}"
            )

    async def search(self, apps: List[str], query: str) -> dict:
        self.logger.info("Initializing autonomous client...")

        if len(apps) == 1:
            formatted_apps = f"'{apps[0]}'"
        else:
            formatted_apps = (
                ", ".join(f"'{app}'" for app in apps[:-1]) + ", and '" + apps[-1] + "'"
            )

        goal = f"""
            Open the browser and visit the sites of {formatted_apps} one by one.
            Search for '{query}'.
            Wait for the search results to load.
            Go through the search results and find items matching '{query}'.
            Compare the prices across {formatted_apps} and pick the best match.
            Tap on the share button on top of the browser and read the link of the product, also note the price after that.
            If no exact match is found, find the closest match."""

        try:
            agent = DroidAgent(
                goal=goal, config=self.config, llms=self.llm, output_model=ProductInfo
            )
            result = await agent.run()

            if result.success and result.structured_output:
                self.logger.debug("Structured Output", result.structured_output)
                product_result: ProductInfo = result.structured_output
                self.logger.info(
                    f"Search for '{query}' successfully completed on {formatted_apps}."
                )
                product = [{"link": product_result.link, "price": product_result.link}]

                return product

        except Exception as exception:
            self.logger.error(
                f"Encountered an exception while executing task: {exception}"
            )
